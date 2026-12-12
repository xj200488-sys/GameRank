#!/usr/bin/env python3
"""Fetch China App Store Games charts and save a daily snapshot."""
import json
import time
from datetime import datetime, timezone, timedelta
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
TZ = timezone(timedelta(hours=8))

def fetch_chart(kind):
    url = f"https://rss.applemarketingtools.com/api/v2/cn/apps/top-{kind}/100/apps.json"
    last_error = None
    for attempt in range(1, 4):
        try:
            request = Request(url, headers={
                "User-Agent": "Mozilla/5.0 (compatible; GameRank/1.0)",
                "Accept": "application/json",
            })
            with urlopen(request, timeout=90) as response:
                payload = json.load(response)
            results = payload.get("feed", {}).get("results", [])
            if not results:
                raise RuntimeError(f"Apple returned an empty {kind} chart")
            return [{
                "id": item.get("id"),
                "name": item.get("name"),
                "artist": item.get("artistName"),
                "url": item.get("url"),
                "artwork": item.get("artworkUrl100"),
                "category": (item.get("genres") or [{}])[0].get("name", "游戏"),
            } for item in results]
        except (TimeoutError, URLError, HTTPError, json.JSONDecodeError, RuntimeError) as exc:
            last_error = exc
            print(f"{kind} chart attempt {attempt}/3 failed: {exc}", flush=True)
            if attempt < 3:
                time.sleep(attempt * 10)
    raise RuntimeError(f"Could not fetch Apple {kind} chart after 3 attempts: {last_error}")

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
    print(f"Saved {len(free)} free and {len(paid)} paid games.", flush=True)

if __name__ == "__main__":
    main()
