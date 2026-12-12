#!/usr/bin/env python3
"""Collect auditable daily Apple China App Store Games chart snapshots."""
import hashlib
import json
import os
import tempfile
import time
from datetime import datetime, timezone, timedelta
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
TZ = timezone(timedelta(hours=8))
GENRE_ID = "6014"
BASE = "https://itunes.apple.com/cn/rss"
PROVIDER = "Apple App Store RSS"
HISTORY_DAYS = 90


def chart_url(kind):
    slug = "topfreeapplications" if kind == "free" else "toppaidapplications"
    return f"{BASE}/{slug}/limit=100/genre={GENRE_ID}/json"


def validate_chart(apps, kind):
    if not 10 <= len(apps) <= 100:
        raise ValueError(f"{kind}: expected 10-100 games, got {len(apps)}")
    ids = [x.get("id") for x in apps]
    if any(not x for x in ids):
        raise ValueError(f"{kind}: missing game ID")
    if len(ids) != len(set(ids)):
        raise ValueError(f"{kind}: duplicate game IDs")
    for game in apps:
        if not game.get("name") or not game.get("url", "").startswith("https://apps.apple.com/"):
            raise ValueError(f"{kind}: invalid name or App Store URL for {game.get('id')}")


def fetch_chart(kind):
    url = chart_url(kind)
    last_error = None
    for attempt in range(1, 4):
        try:
            req = Request(url, headers={
                "User-Agent": "GameRank/4.2 (+https://github.com/xj200488-sys/GameRank)",
                "Accept": "application/json",
            })
            with urlopen(req, timeout=45) as response:
                payload = json.load(response)
            feed = payload.get("feed", {})
            entries = feed.get("entry", [])
            apps = []
            for entry in entries:
                images = entry.get("im:image", [])
                links = entry.get("link") or []
                app_id = entry.get("id", {}).get("attributes", {}).get("im:id")
                app_url = next((
                    x.get("attributes", {}).get("href", "")
                    for x in links
                    if isinstance(x, dict) and str(x.get("attributes", {}).get("href", "")).startswith("https://apps.apple.com/")
                ), "")
                apps.append({
                    "id": str(app_id) if app_id else "",
                    "name": entry.get("im:name", {}).get("label", ""),
                    "artist": entry.get("im:artist", {}).get("label", ""),
                    "url": app_url,
                    "artwork": images[-1].get("label", "") if images else "",
                    "category": entry.get("category", {}).get("attributes", {}).get("label", "游戏"),
                })
            validate_chart(apps, kind)
            canonical = json.dumps(apps, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
            return apps, {
                "provider": PROVIDER,
                "endpoint": url,
                "storefront": "cn",
                "platform": "iOS",
                "category": "Games",
                "chart": "Top Free" if kind == "free" else "Top Paid",
                "genre_id": GENRE_ID,
                "fetched_at": datetime.now(TZ).isoformat(timespec="seconds"),
                "feed_updated_at": feed.get("updated", {}).get("label"),
                "entry_count": len(apps),
                "sha256": hashlib.sha256(canonical).hexdigest(),
            }
        except (TimeoutError, URLError, HTTPError, json.JSONDecodeError, ValueError) as exc:
            last_error = exc
            print(f"{kind} attempt {attempt}/3 failed: {exc}", flush=True)
            if attempt < 3:
                time.sleep(attempt * 5)
    raise RuntimeError(f"Could not fetch {kind} chart: {last_error}")


def atomic_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=path.name, dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(value, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def load_history(path):
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(value, list):
            return value
    except (FileNotFoundError, json.JSONDecodeError):
        pass
    return []


def main():
    now = datetime.now(TZ).isoformat(timespec="seconds")
    free, free_source = fetch_chart("free")
    paid, paid_source = fetch_chart("paid")
    snapshot = {
        "date": now[:10],
        "updated_at": now,
        "market": {"country": "China mainland", "storefront": "cn", "platform": "iOS", "category": "Games"},
        "free": free,
        "paid": paid,
        "provenance": {"free": free_source, "paid": paid_source},
    }

    history_path = DATA / "history.json"
    history = [x for x in load_history(history_path) if x.get("date") != snapshot["date"]]
    history.append(snapshot)
    history.sort(key=lambda x: x.get("date", ""))
    history = history[-HISTORY_DAYS:]

    # Publish only after both chart feeds have passed validation.
    atomic_json(DATA / "latest.json", snapshot)
    atomic_json(history_path, history)
    print(
        f"Saved {len(free)} free + {len(paid)} paid games for {snapshot['date']}; "
        f"{len(history)} dated snapshots retained. "
        f"SHA256 free={free_source['sha256']} paid={paid_source['sha256']}",
        flush=True,
    )


if __name__ == "__main__":
    main()
