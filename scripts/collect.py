#!/usr/bin/env python3
"""Fetch China App Store Games category charts and save a daily snapshot."""
import json
import time
from datetime import datetime, timezone, timedelta
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
TZ = timezone(timedelta(hours=8))
GENRE_ID = "6014"  # Games

def fetch_chart(kind):
    slug = "topfreeapplications" if kind == "free" else "toppaidapplications"
    url = f"https://itunes.apple.com/cn/rss/{slug}/limit=100/genre={GENRE_ID}/json"
    last_error = None
    for attempt in range(1, 4):
        try:
            request = Request(url, headers={
                "User-Agent": "Mozilla/5.0 (compatible; GameRank/1.0)",
                "Accept": "application/json",
            })
            with urlopen(request, timeout=90) as response:
                payload = json.load(response)
            entries = payload.get("feed", {}).get("entry", [])
            if not entries:
                raise RuntimeError(f"Apple returned an empty Games {kind} chart")
            apps = []
            for entry in entries:
                images = entry.get("im:image", [])
                category = entry.get("category", {}).get("attributes", {}).get("label", "游戏")
                apps.append({
                    "id": entry.get("id", {}).get("attributes", {}).get("im:id"),
                    "name": entry.get("im:name", {}).get("label", "未知游戏"),
                    "artist": entry.get("im:artist", {}).get("label", ""),
                    "url": next((link.get("attributes", {}).get("href", "") for link in (entry.get("link") or []) if isinstance(link, dict)), ""),
                    "artwork": images[-1].get("label", "") if images else "",
                    "category": category,
                })
            return apps
        except (TimeoutError, URLError, HTTPError, json.JSONDecodeError, RuntimeError) as exc:
            last_error = exc
            print(f"Games {kind} chart attempt {attempt}/3 failed: {exc}", flush=True)
            if attempt < 3:
                time.sleep(attempt * 10)
    raise RuntimeError(f"Could not fetch Apple Games {kind} chart after 3 attempts: {last_error}")

def main():
    now = datetime.now(TZ).isoformat(timespec="seconds")
    free = fetch_chart("free")
    paid = fetch_chart("paid")
    latest = {"updated_at": now, "free": free, "paid": paid}
    DATA.mkdir(exist_ok=True)
    (DATA / "latest.json").write_text(json.dumps(latest, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")
    history_path = DATA / "history.json"
    try:
        history = json.loads(history_path.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        history = []
    day = now[:10]
    history = [entry for entry in history if entry.get("date") != day]
    history.append({"date": day, "updated_at": now, "free": free, "paid": paid})
    history_path.write_text(json.dumps(history[-30:], ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")
    print(f"Saved {len(free)} free Games and {len(paid)} paid Games.", flush=True)

if __name__ == "__main__":
    main()
