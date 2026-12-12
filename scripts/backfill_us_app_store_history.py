#!/usr/bin/env python3
"""Backfill missing US App Store Games charts from PastCharts monthly archives."""
import csv
import gzip
import hashlib
import io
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
BASE = "https://pastcharts.com/data/charts/app-store/us"
USER_AGENT = "GameRank/2.0 (+https://github.com/xj200488-sys/GameRank)"
HISTORY_DAYS = 90


def fetch_month(month):
    """Fetch a compressed monthly CSV archive for the US App Store."""
    url = f"{BASE}/{month}.csv.gz"
    req = Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/gzip"})
    last_error = None
    for attempt in range(2):
        try:
            with urlopen(req, timeout=60) as response:
                raw = response.read()
            if raw.startswith(b"\x1f\x8b"):
                raw = gzip.decompress(raw)
            text = raw.decode("utf-8-sig")
            rows = list(csv.DictReader(io.StringIO(text)))
            if rows:
                print(
                    "PastCharts archive schema: "
                    f"columns={list(rows[0].keys())}; "
                    f"dates={min(str(x.get('date', '')) for x in rows)}..{max(str(x.get('date', '')) for x in rows)}; "
                    f"charts={sorted({str(x.get('chart', '')) for x in rows})}; "
                    f"categories={sorted({str(x.get('category', '')) for x in rows})}; "
                    f"games_by_date={ {day: {chart: sum(1 for x in rows if str(x.get('date', ''))[:10] == day and str(x.get('category', '')).lower() == 'games' and str(x.get('chart', '')).lower() == chart) for chart in ('free', 'paid')} for day in sorted({str(x.get('date', ''))[:10] for x in rows})} }",
                    flush=True,
                )
            return rows, url
        except HTTPError as exc:
            if exc.code == 404:
                raise FileNotFoundError(f"No PastCharts monthly archive for {month}") from exc
            last_error = exc
        except (URLError, TimeoutError, OSError, UnicodeDecodeError, csv.Error) as exc:
            last_error = exc
        if attempt == 0:
            time.sleep(2)
    raise RuntimeError(f"Could not fetch {url}: {last_error}")


def normalize_monthly(rows, day, chart):
    """Select and validate one US Games chart from a monthly PastCharts CSV."""
    if chart not in ("free", "paid"):
        raise ValueError(f"Unsupported chart: {chart}")
    normalized = []
    for item in rows:
        row_date = str(item.get("date") or "")[:10]
        row_chart = str(item.get("chart") or "").strip().lower().replace("_", " ")
        row_category = str(item.get("category") or "").strip().lower()
        if row_date != day:
            continue
        if row_chart not in (chart, f"top {chart}", f"top_{chart}"):
            continue
        if row_category not in ("games", "game"):
            continue
        app_id = item.get("app_id") or item.get("id")
        name = item.get("name") or item.get("title")
        if not app_id or not name:
            continue
        try:
            rank = int(item.get("rank") or len(normalized) + 1)
        except (TypeError, ValueError):
            continue
        normalized.append({
            "id": str(app_id),
            "rank": rank,
            "name": str(name),
            "artist": str(item.get("developer") or item.get("artist") or ""),
            "url": f"https://apps.apple.com/us/app/id{app_id}",
            "artwork": "",
            "category": "Games",
        })
    normalized.sort(key=lambda item: item["rank"])
    if not 10 <= len(normalized) <= 100:
        raise ValueError(f"Expected 10-100 US Games {chart} rows for {day}, received {len(normalized)}")
    ids = [item["id"] for item in normalized]
    if len(ids) != len(set(ids)):
        raise ValueError(f"Duplicate app IDs in US Games {chart} archive for {day}")
    ranks = [item["rank"] for item in normalized]
    if len(ranks) != len(set(ranks)):
        raise ValueError(f"Duplicate ranks in US Games {chart} archive for {day}")
    return normalized[:20]


def normalize(payload, day):
    """Normalize the legacy single-day JSON response (kept for compatibility tests)."""
    if not isinstance(payload, dict):
        raise ValueError("PastCharts response must be an object")
    if str(payload.get("store", "App Store")).lower() not in ("app store", "app-store"):
        raise ValueError("Unexpected store")
    if str(payload.get("country", "us")).lower() not in ("us", "united states"):
        raise ValueError("Unexpected country")
    if str(payload.get("chart", "free")).lower() not in ("free", "top free", "top_free"):
        raise ValueError("Unexpected chart")
    if str(payload.get("category", "Games")).lower() not in ("games", "game"):
        raise ValueError("Unexpected category")
    if str(payload.get("date") or day)[:10] != day:
        raise ValueError(f"Source date mismatch for {day}")
    apps = payload.get("apps")
    if not isinstance(apps, list):
        raise ValueError("PastCharts response is missing apps[]")
    rows = []
    for item in apps:
        if not isinstance(item, dict):
            continue
        app_id = item.get("id") or item.get("app_id")
        name = item.get("name") or item.get("title")
        if not app_id or not name:
            continue
        rows.append({
            "id": str(app_id), "name": str(name),
            "artist": str(item.get("developer") or item.get("artist") or ""),
            "url": f"https://apps.apple.com/us/app/id{app_id}",
            "artwork": "", "category": "Games",
        })
    if not 10 <= len(rows) <= 100:
        raise ValueError(f"Expected 10-100 games for {day}, received {len(rows)}")
    ids = [item["id"] for item in rows]
    if len(ids) != len(set(ids)):
        raise ValueError(f"Duplicate app IDs for {day}")
    return rows[:20]


def source_metadata(chart, rows, url, fetched_at):
    canonical = json.dumps(rows, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return {
        "provider": "PastCharts",
        "source_type": "pastcharts_monthly_archive",
        "endpoint": url,
        "storefront": "us",
        "platform": "iOS",
        "category": "Games",
        "chart": "Top Free" if chart == "free" else "Top Paid",
        "fetched_at": fetched_at,
        "entry_count": len(rows),
        "sha256": hashlib.sha256(canonical).hexdigest(),
        "source_note": "Historical monthly archive. Credit PastCharts with a link; underlying Apple rankings and app names remain subject to their owners' terms.",
    }


def make_snapshot_charts(day, free, paid, url, fetched_at):
    return {
        "date": day,
        "updated_at": fetched_at,
        "market": {
            "country": "United States", "country_code": "us", "storefront": "us",
            "platform": "iOS", "device": "iPhone", "category": "Games", "genre_id": "6014",
        },
        "free": free,
        "paid": paid,
        "provenance": {
            "free": source_metadata("free", free, url, fetched_at),
            "paid": source_metadata("paid", paid, url, fetched_at),
        },
    }


def make_snapshot(day, rows, url, fetched_at):
    """Legacy single-chart snapshot helper retained for existing tests."""
    snapshot = make_snapshot_charts(day, rows, [], url, fetched_at)
    snapshot["provenance"]["paid"] = None
    snapshot["provenance"]["free"]["source_type"] = "pastcharts_daily_archive"
    return snapshot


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
    # PastCharts dates are UTC and its published archive starts on 2026-11-06.
    # Scan the available archive window (bounded by our 90-day retention), not just
    # the most recent week; only dates with verified rows are imported.
    latest_completed = datetime.now(timezone.utc).date() - timedelta(days=1)
    archive_start = max(date(2026, 11, 6), latest_completed - timedelta(days=HISTORY_DAYS - 1))
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    history_path = DATA / "history-us.json"
    latest_path = DATA / "latest-us.json"
    existing = {item.get("date"): item for item in load_history(history_path) if item.get("date")}

    day_count = (latest_completed - archive_start).days + 1
    days = [(archive_start + timedelta(days=offset)).isoformat() for offset in range(max(0, day_count))]
    months = sorted({day[:7] for day in days})
    monthly_rows = {}
    for month in months:
        try:
            monthly_rows[month] = fetch_month(month)
            print(f"Loaded PastCharts US monthly archive {month}: {len(monthly_rows[month][0])} rows", flush=True)
        except Exception as exc:
            print(f"US monthly archive unavailable for {month}: {exc}", flush=True)

    added_dates = 0
    filled_charts = 0
    for day in days:
        current = existing.get(day) or {
            "date": day,
            "updated_at": fetched_at,
            "market": {
                "country": "United States", "country_code": "us", "storefront": "us",
                "platform": "iOS", "device": "iPhone", "category": "Games", "genre_id": "6014",
            },
            "free": [], "paid": [], "provenance": {},
        }
        rows_and_url = monthly_rows.get(day[:7])
        if not rows_and_url:
            continue
        rows, url = rows_and_url
        changed = False
        for chart in ("free", "paid"):
            if current.get(chart):
                continue
            try:
                chart_rows = normalize_monthly(rows, day, chart)
                current[chart] = chart_rows
                current.setdefault("provenance", {})[chart] = source_metadata(chart, chart_rows, url, fetched_at)
                filled_charts += 1
                changed = True
                print(f"Backfilled US App Store Games {chart} {day}: {len(chart_rows)} entries", flush=True)
            except Exception as exc:
                print(f"Rejected US App Store Games {chart} {day}: {exc}", flush=True)
        if changed:
            current["updated_at"] = fetched_at
            existing[day] = current
            added_dates += 1

    if not existing:
        raise RuntimeError("No US App Store history exists; nothing to save.")
    history = [existing[key] for key in sorted(existing)][-HISTORY_DAYS:]
    atomic_json(history_path, history)
    if not latest_path.exists() and history:
        atomic_json(latest_path, history[-1])
    print(
        f"US App Store history: updated_dates={added_dates}, filled_charts={filled_charts}, "
        f"total_dates={len(history)}",
        flush=True,
    )


if __name__ == "__main__":
    collect()
