#!/usr/bin/env python3
"""Import auditable daily US Google Play Games Top Free snapshots from PastCharts."""
import hashlib
import json
import os
import tempfile
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
BASE = "https://pastcharts.com/charts/google-play/us/free/games"
PROVIDER = "PastCharts"
HISTORY_DAYS = 90
USER_AGENT = "GameRank/1.0 (+https://github.com/xj200488-sys/GameRank)"


def fetch_json(day):
    url = f"{BASE}/{day}/data.json"
    request = Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    last_error = None
    for attempt in range(2):
        try:
            with urlopen(request, timeout=35) as response:
                payload = json.load(response)
            return payload, url
        except HTTPError as exc:
            if exc.code == 404:
                raise FileNotFoundError(f"No archived Google Play chart for {day}") from exc
            last_error = exc
        except (URLError, TimeoutError, json.JSONDecodeError) as exc:
            last_error = exc
        if attempt == 0:
            time.sleep(2)
    raise RuntimeError(f"Could not fetch {url}: {last_error}")


def normalize(payload, day):
    if not isinstance(payload, dict):
        raise ValueError("PastCharts response must be a JSON object")
    if str(payload.get("store", "Google Play")).strip().lower() not in ("google play", "google-play"):
        raise ValueError(f"Unexpected store: {payload.get('store')}")
    if str(payload.get("chart", "free")).strip().lower() not in ("free", "top free", "top_free"):
        raise ValueError(f"Unexpected chart type: {payload.get('chart')}")
    if str(payload.get("category", "Games")).strip().lower() not in ("games", "game"):
        raise ValueError(f"Unexpected category: {payload.get('category')}")
    apps = payload.get("apps")
    if not isinstance(apps, list):
        raise ValueError("PastCharts response is missing apps[]")
    rows = []
    for item in apps:
        if not isinstance(item, dict):
            continue
        app_id = item.get("id") or item.get("app_id") or item.get("appId")
        name = item.get("name") or item.get("title")
        try:
            rank = int(item.get("rank"))
        except (TypeError, ValueError):
            continue
        if not app_id or not name or rank < 1:
            continue
        package = str(app_id)
        rows.append({
            "id": package,
            "rank": rank,
            "name": str(name),
            "developer": str(item.get("developer") or item.get("artist") or ""),
            "previous_rank": item.get("previousRank", item.get("previous_rank")),
            "url": f"https://play.google.com/store/apps/details?id={package}",
        })
    rows.sort(key=lambda row: row["rank"])
    if not 10 <= len(rows) <= 200:
        raise ValueError(f"Expected 10-200 ranked games for {day}, received {len(rows)}")
    ids = [row["id"] for row in rows]
    ranks = [row["rank"] for row in rows]
    if len(ids) != len(set(ids)):
        raise ValueError(f"Duplicate package IDs in {day}")
    if len(ranks) != len(set(ranks)):
        raise ValueError(f"Duplicate ranks in {day}")
    if any(row["rank"] > 200 for row in rows):
        raise ValueError(f"Unexpected rank over 200 in {day}")
    return rows[:100]


def snapshot_for(day, rows, source_url, fetched_at):
    canonical = json.dumps(rows, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return {
        "date": day,
        "updated_at": fetched_at,
        "market": {
            "country": "United States",
            "country_code": "us",
            "platform": "Android",
            "store": "Google Play",
            "category": "Games",
            "chart": "Top Free",
        },
        "games": rows,
        "provenance": {
            "provider": PROVIDER,
            "source_type": "pastcharts_daily_archive",
            "endpoint": source_url,
            "source_note": "Daily archived public chart; rankings and app metadata remain subject to Google Play terms.",
            "fetched_at": fetched_at,
            "entry_count": len(rows),
            "sha256": hashlib.sha256(canonical).hexdigest(),
        },
    }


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
        return value if isinstance(value, list) else []
    except (OSError, json.JSONDecodeError):
        return []


def collect():
    # PastCharts archives completed UTC dates. Try the latest seven completed days;
    # unavailable dates remain missing and are never fabricated or copied forward.
    latest_completed = datetime.now(timezone.utc).date() - timedelta(days=1)
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    new_snapshots = []
    for offset in range(7):
        day = (latest_completed - timedelta(days=offset)).isoformat()
        try:
            payload, source_url = fetch_json(day)
            rows = normalize(payload, day)
            declared_date = str(payload.get("date") or day)[:10]
            if declared_date != day:
                raise ValueError(f"Date mismatch: requested {day}, source returned {declared_date}")
            if str(payload.get("country", "us")).lower() not in ("us", "united states"):
                raise ValueError(f"Unexpected country in {day}: {payload.get('country')}")
            new_snapshots.append(snapshot_for(day, rows, source_url, fetched_at))
            print(f"Validated Google Play US Games {day}: {len(rows)} entries", flush=True)
        except FileNotFoundError as exc:
            print(str(exc), flush=True)
        except Exception as exc:
            print(f"Rejected Google Play snapshot {day}: {exc}", flush=True)

    if not new_snapshots:
        raise RuntimeError("No valid Google Play US Games snapshots were available; existing files were left unchanged.")

    history_path = DATA / "history-google-play-us.json"
    latest_path = DATA / "latest-google-play-us.json"
    by_date = {item.get("date"): item for item in load_history(history_path) if item.get("date")}
    for item in new_snapshots:
        by_date[item["date"]] = item
    history = [by_date[key] for key in sorted(by_date)][-HISTORY_DAYS:]
    latest = history[-1]
    atomic_json(history_path, history)
    atomic_json(latest_path, latest)
    print(f"Saved Google Play US: latest={latest['date']}, snapshots={len(history)}", flush=True)


if __name__ == "__main__":
    collect()
