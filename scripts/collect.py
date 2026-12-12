#!/usr/bin/env python3
"""Fetch the China App Store Games top charts and save a daily snapshot."""
import json
import os
from datetime import datetime, timezone, timedelta
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
TZ = timezone(timedelta(hours=8))

def fetch_chart(kind):
    url = f"https://rss.applemarketingtools.com/api/v2/cn/apps/top-{kind}/100/apps.json"
    request = Request(url, headers={"User-Agent": "GameRank/1.0"})
    with urlopen(request, timeout=30) as response:
        payload = json.load(response)
    results = payload.get("feed", {}).get("results", [])
    return [{
        "id": item.get("id"),
        "name": item.get("name"),
        "artist": item.get("artistName"),
        "url": item.get("url"),
        "artwork": item.get("artworkUrl100"),
        "category": (item.get("genres") or [{}])[0].get("name", "游戏"),
    } for item in results]

def main():
    now = datetime.now(TZ).isoformat(timespec="seconds")
    latest = {"updated_at": now, "free": fetch_chart("free"), "paid": fetch_chart("paid")}
    DATA.mkdir(exist_ok=True)
    (DATA / "latest.json").write_text(json.dumps(latest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    history_path = DATA / "history.json"
    try:
        history = json.loads(history_path.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        history = []
    day = now[:10]
    history = [entry for entry in history if entry.get("date") != day]
    history.append({"date": day, "updated_at": now, "free": latest["free"], "paid": latest["paid"]})
    history = history[-30:]
    history_path.write_text(json.dumps(history, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Saved {len(latest['free'])} free and {len(latest['paid'])} paid games.")

if __name__ == "__main__":
    main()
