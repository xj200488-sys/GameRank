#!/usr/bin/env python3
"""Live smoke test for the two US App Store Games RSS feeds.

This test performs real HTTP requests. It does not write production snapshots.
"""
import json
import time
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

BASE = "https://itunes.apple.com/us/rss/{chart}/limit=10/genre=6014/json"
CHARTS = {
    "free": "topfreeapplications",
    "paid": "toppaidapplications",
}


def request_json(url):
    last_error = None
    for attempt in range(1, 4):
        try:
            request = Request(url, headers={
                "User-Agent": "GameRank-US-Feed-Smoke-Test/1.0",
                "Accept": "application/json",
            })
            with urlopen(request, timeout=35) as response:
                status = response.status
                content_type = response.headers.get("Content-Type", "")
                payload = json.load(response)
            if status != 200:
                raise RuntimeError(f"HTTP {status}")
            if not isinstance(payload, dict) or not isinstance(payload.get("feed"), dict):
                raise ValueError("Response does not contain feed object")
            return payload, status, content_type
        except (HTTPError, URLError, TimeoutError, json.JSONDecodeError, ValueError, RuntimeError) as exc:
            last_error = f"{type(exc).__name__}: {exc}"
            print(f"Attempt {attempt}/3 failed: {last_error}", flush=True)
            if attempt < 3:
                time.sleep(attempt * 4)
    raise RuntimeError(f"Request failed after 3 attempts: {last_error}")


def normalize(entry, rank):
    app_id = (entry.get("id") or {}).get("attributes", {}).get("im:id")
    images = entry.get("im:image") or []
    links = entry.get("link") or []
    app_url = next((
        item.get("attributes", {}).get("href", "")
        for item in links
        if isinstance(item, dict)
        and str(item.get("attributes", {}).get("href", "")).startswith("https://apps.apple.com/")
    ), "")
    category = (entry.get("category") or {}).get("attributes", {})
    return {
        "rank": rank,
        "id": str(app_id or ""),
        "name": (entry.get("im:name") or {}).get("label", ""),
        "developer": (entry.get("im:artist") or {}).get("label", ""),
        "app_url": app_url,
        "artwork": images[-1].get("label", "") if images else "",
        "category": category.get("label", ""),
        "category_id": category.get("im:id") or category.get("term", ""),
    }


def main():
    report = {
        "tested_at": datetime.now(timezone.utc).isoformat(),
        "storefront": "us",
        "device": "iPhone",
        "category": "Games",
        "genre_id": "6014",
        "results": {},
        "passed": False,
    }
    errors = []
    for kind, slug in CHARTS.items():
        url = BASE.format(chart=slug)
        try:
            payload, status, content_type = request_json(url)
            feed = payload["feed"]
            entries = feed.get("entry") or []
            rows = [normalize(entry, index) for index, entry in enumerate(entries, 1)]
            ids = [row["id"] for row in rows]
            checks = {
                "http_200": status == 200,
                "json_feed_present": isinstance(feed, dict),
                "at_least_10_entries": len(rows) >= 10,
                "unique_app_ids": len(ids) == len(set(ids)) and all(ids),
                "all_names_present": all(row["name"] for row in rows),
                "all_developers_present": all(row["developer"] for row in rows),
                "all_app_store_links_present": all(row["app_url"] for row in rows),
                "all_artwork_present": all(row["artwork"] for row in rows),
            }
            passed = all(checks.values())
            report["results"][kind] = {
                "endpoint": url,
                "http_status": status,
                "content_type": content_type,
                "feed_title": (feed.get("title") or {}).get("label", ""),
                "feed_updated": (feed.get("updated") or {}).get("label", ""),
                "entry_count": len(rows),
                "checks": checks,
                "top_10": rows[:10],
                "passed": passed,
            }
            if not passed:
                errors.append(f"{kind}: failed checks {[key for key, value in checks.items() if not value]}")
        except Exception as exc:
            report["results"][kind] = {"endpoint": url, "error": str(exc), "passed": False}
            errors.append(f"{kind}: {exc}")

    report["passed"] = not errors
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if errors:
        raise SystemExit("US App Store RSS smoke test FAILED: " + "; ".join(errors))
    print("US App Store Games Top Free and Top Paid RSS feeds: PASS")


if __name__ == "__main__":
    main()

# Trigger live feed test after workflow registration.
