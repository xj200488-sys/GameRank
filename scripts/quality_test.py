#!/usr/bin/env python3
"""Static and data-integrity checks for the iPhone App Store GameRank edition."""
import json
import py_compile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def validate_history(filename, storefront):
    history = json.loads((ROOT / "data" / filename).read_text(encoding="utf-8"))
    assert isinstance(history, list) and history, f"{filename}: history is empty"
    dates = [item["date"] for item in history]
    assert dates == sorted(set(dates)), f"{filename}: dates must be unique and sorted"
    for item in history:
        date.fromisoformat(item["date"])
        market = item.get("market", {})
        # Older verified snapshots predate the market metadata envelope.
        # Validate metadata whenever it exists; do not rewrite old provenance.
        if market:
            assert market.get("storefront") == storefront, f"{filename}: wrong storefront"
            assert market.get("platform") == "iOS", f"{filename}: wrong platform"
            assert market.get("category") == "Games", f"{filename}: wrong category"
        for chart in ("free", "paid"):
            rows = item.get(chart, [])
            assert isinstance(rows, list), f"{filename} {item['date']} {chart}: not a list"
            if rows:
                assert 10 <= len(rows) <= 100, f"{filename} {item['date']} {chart}: invalid row count"
                ids = [str(row.get("id", "")) for row in rows]
                assert all(ids) and len(ids) == len(set(ids)), f"{filename} {item['date']} {chart}: invalid IDs"
                assert all(row.get("name") for row in rows), f"{filename} {item['date']} {chart}: missing name"
    return history


def main():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    required = [
        'data-board="us-ios"', 'data-board="cn-ios"',
        'data-chart="free"', 'data-chart="paid"',
        'id="movementFilter"', 'id="exportCsv"', 'id="refreshData"',
        "历史数据质量", "SHA-256", "prefers-reduced-motion",
    ]
    missing = [item for item in required if item not in html]
    assert not missing, f"Homepage missing current product features: {missing}"
    for retired in ("Google Play", "us-android", "Steam", "Roblox"):
        assert retired not in html, f"Retired product scope still appears in homepage: {retired}"

    for path in ("scripts/collect.py", "scripts/backfill_us_app_store_history.py"):
        py_compile.compile(str(ROOT / path), doraise=True)

    for latest_name, history_name, storefront in (
        ("latest-us.json", "history-us.json", "us"),
        ("latest.json", "history.json", "cn"),
    ):
        latest = json.loads((ROOT / "data" / latest_name).read_text(encoding="utf-8"))
        history = validate_history(history_name, storefront)
        assert history[-1]["date"] == latest["date"], f"{latest_name}: latest/history mismatch"
        for chart in ("free", "paid"):
            rows = latest.get(chart, [])
            assert 10 <= len(rows) <= 100, f"{latest_name} {chart}: invalid current chart size"
            assert len({str(row["id"]) for row in rows}) == len(rows)

    print("STATIC CHECK: PASS (US/CN iPhone charts, current UI controls, data integrity, collector syntax)")


if __name__ == "__main__":
    main()
