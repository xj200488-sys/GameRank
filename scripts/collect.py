#!/usr/bin/env python3
"""Collect auditable daily Apple App Store Games charts for the United States."""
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
# Keep the daily collector aligned with the assignment's Top 10 requirement.
CHART_LIMIT = 10
PROVIDER = "Apple App Store RSS"
HISTORY_DAYS = 90
MARKETS = {
    "us": {"name": "United States", "label": "United States"},
}


def chart_url(kind, country="us"):
    if country not in MARKETS:
        raise ValueError(f"Unsupported storefront: {country}")
    slug = "topfreeapplications" if kind == "free" else "toppaidapplications"
    return f"https://itunes.apple.com/{country}/rss/{slug}/limit={CHART_LIMIT}/genre={GENRE_ID}/json"


def validate_chart(apps, kind):
    if len(apps) != CHART_LIMIT:
        raise ValueError(f"{kind}: expected exactly {CHART_LIMIT} games, got {len(apps)}")
    ids = [x.get("id") for x in apps]
    if any(not x for x in ids):
        raise ValueError(f"{kind}: missing game ID")
    if len(ids) != len(set(ids)):
        raise ValueError(f"{kind}: duplicate game IDs")
    for game in apps:
        if not game.get("name") or not game.get("url", "").startswith("https://apps.apple.com/"):
            raise ValueError(f"{kind}: invalid name or App Store URL for {game.get('id')}")


def fetch_chart(kind, country="us"):
    url = chart_url(kind, country)
    last_error = None
    for attempt in range(1, 4):
        try:
            req = Request(url, headers={
                "User-Agent": "GameRank/5.0 (+https://github.com/xj200488-sys/GameRank)",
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
                    "category": entry.get("category", {}).get("attributes", {}).get("label", "Games"),
                })
            validate_chart(apps, kind)
            canonical = json.dumps(apps, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
            return apps, {
                "provider": PROVIDER,
                "source_type": "apple_official_rss",
                "endpoint": url,
                "storefront": country,
                "platform": "iOS",
                "device": "iPhone",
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
            print(f"{country} {kind} attempt {attempt}/3 failed: {exc}", flush=True)
            if attempt < 3:
                time.sleep(attempt * 5)
    raise RuntimeError(f"Could not fetch {country} {kind} chart: {last_error}")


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


def top10_rows(rows):
    """Return a stable, de-duplicated Top 10 while preserving source ranks."""
    ranked = []
    seen = set()
    for index, game in enumerate(rows if isinstance(rows, list) else [], start=1):
        if not isinstance(game, dict) or not game.get("id"):
            continue
        app_id = str(game["id"])
        if app_id in seen:
            continue
        seen.add(app_id)
        try:
            rank = int(game.get("rank") or index)
        except (TypeError, ValueError):
            rank = index
        if rank < 1:
            rank = index
        ranked.append((rank, index, game))
    ranked.sort(key=lambda item: (item[0], item[1]))
    return [{**game, "id": str(game["id"]), "rank": rank}
            for rank, _, game in ranked[:CHART_LIMIT]]


def normalize_history_snapshot(snapshot):
    """Normalize a newly collected snapshot to the Top 10 contract."""
    item = dict(snapshot)
    provenance = dict(item.get("provenance") or {})
    for chart in ("free", "paid"):
        rows = top10_rows(item.get(chart))
        item[chart] = rows
        metadata = provenance.get(chart)
        if isinstance(metadata, dict):
            metadata = dict(metadata)
            canonical = json.dumps(rows, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
            metadata["entry_count"] = len(rows)
            metadata["sha256"] = hashlib.sha256(canonical).hexdigest()
            metadata["stored_limit"] = CHART_LIMIT
            provenance[chart] = metadata
    item["provenance"] = provenance
    return item


def load_history(path):
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return []
    except json.JSONDecodeError as exc:
        raise ValueError(f"History file contains invalid JSON: {path}") from exc
    if not isinstance(value, list):
        raise ValueError(f"History file must contain a JSON array: {path}")
    return value


def market_paths(country):
    if country == "us":
        return DATA / "latest-us.json", DATA / "history-us.json"
    raise ValueError(f"Unsupported storefront: {country}")


def build_snapshot(country, now, free, free_source, paid, paid_source):
    return {
        "date": now[:10],
        "updated_at": now,
        "market": {
            "country": MARKETS[country]["name"],
            "country_code": country,
            "storefront": country,
            "platform": "iOS",
            "device": "iPhone",
            "category": "Games",
            "genre_id": GENRE_ID,
        },
        "free": free,
        "paid": paid,
        "provenance": {"free": free_source, "paid": paid_source},
    }


def collect_market(country, now):
    # Keep free and paid charts for a market in one validated daily snapshot.
    free, free_source = fetch_chart("free", country)
    paid, paid_source = fetch_chart("paid", country)
    snapshot = normalize_history_snapshot(build_snapshot(country, now, free, free_source, paid, paid_source))

    latest_path, history_path = market_paths(country)
    # Preserve older snapshots exactly as recorded; they may contain 20 rows and
    # their provenance hashes must not be rewritten just because new collection is Top 10.
    history = [x for x in load_history(history_path) if x.get("date") != snapshot["date"]]
    history.append(snapshot)
    history.sort(key=lambda x: x.get("date", ""))
    history = history[-HISTORY_DAYS:]
    atomic_json(latest_path, snapshot)
    atomic_json(history_path, history)
    print(
        f"Saved {country}: {len(snapshot['free'])} free + {len(snapshot['paid'])} paid "
        f"games for {snapshot['date']}; {len(history)} dated snapshots retained. "
        f"SHA256 free={snapshot['provenance']['free']['sha256']} "
        f"paid={snapshot['provenance']['paid']['sha256']}",
        flush=True,
    )


def main():
    now = datetime.now(TZ).isoformat(timespec="seconds")
    failures = []
    # One market's temporary feed failure must not block the other market.
    for country in MARKETS:
        try:
            collect_market(country, now)
        except Exception as exc:
            failures.append(f"{country}: {exc}")
            print(f"Market collection failed for {country}: {exc}", flush=True)
    if failures:
        raise RuntimeError("One or more markets failed: " + "; ".join(failures))

if __name__ == "__main__":
    main()
