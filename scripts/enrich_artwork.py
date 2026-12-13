#!/usr/bin/env python3
"""Fill missing game icons using Apple's public iTunes Lookup API."""
import json
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
BATCH_SIZE = 50
USER_AGENT = "GameRank/5.0 (+https://github.com/xj200488-sys/GameRank)"


def lookup_artwork(app_ids):
    """Return App Store artwork URLs keyed by app ID."""
    if not app_ids:
        return {}
    params = urlencode({"id": ",".join(map(str, app_ids)), "country": "us"})
    url = "https://itunes.apple.com/lookup?" + params
    request = Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urlopen(request, timeout=30) as response:
        payload = json.load(response)
    result = {}
    for item in payload.get("results", []):
        app_id = str(item.get("trackId", ""))
        artwork = item.get("artworkUrl512") or item.get("artworkUrl100") or item.get("artworkUrl60") or ""
        if app_id and artwork.startswith("https://"):
            result[app_id] = artwork
    return result


def main():
    paths = [DATA / "latest-us.json", DATA / "history-us.json"]
    documents = {}
    app_ids = set()
    for path in paths:
        if not path.exists():
            continue
        value = json.loads(path.read_text(encoding="utf-8"))
        documents[path] = value
        snapshots = value if isinstance(value, list) else [value]
        for snapshot in snapshots:
            for chart in ("free", "paid"):
                for game in snapshot.get(chart, []) or []:
                    if game.get("id") and not game.get("artwork"):
                        app_ids.add(str(game["id"]))

    if not app_ids:
        print("All stored games already have artwork.")
        return

    artwork_by_id = {}
    ordered_ids = sorted(app_ids)
    for start in range(0, len(ordered_ids), BATCH_SIZE):
        batch = ordered_ids[start:start + BATCH_SIZE]
        for attempt in range(1, 4):
            try:
                artwork_by_id.update(lookup_artwork(batch))
                break
            except (TimeoutError, URLError, HTTPError, json.JSONDecodeError) as exc:
                print(f"Artwork lookup batch failed (attempt {attempt}/3): {exc}", flush=True)
                if attempt == 3:
                    print("Continuing without unavailable artwork; chart collection remains valid.")
                else:
                    time.sleep(attempt * 3)

    changed = 0
    for path, value in documents.items():
        snapshots = value if isinstance(value, list) else [value]
        for snapshot in snapshots:
            for chart in ("free", "paid"):
                for game in snapshot.get(chart, []) or []:
                    app_id = str(game.get("id", ""))
                    if not game.get("artwork") and app_id in artwork_by_id:
                        game["artwork"] = artwork_by_id[app_id]
                        game["artwork_source"] = "Apple iTunes Lookup API"
                        changed += 1
        if changed:
            path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Filled {changed} missing game icons from Apple metadata.")


if __name__ == "__main__":
    main()
