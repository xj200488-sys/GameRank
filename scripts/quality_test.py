#!/usr/bin/env python3
"""Static and data-integrity checks for the focused three-view GameRank edition."""
import json
import py_compile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def validate_history(filename, storefront):
    history = json.loads((ROOT / "data" / filename).read_text(encoding="utf-8"))
    assert isinstance(history, list) and history
    dates = [item["date"] for item in history]
    assert dates == sorted(set(dates))
    for item in history:
        date.fromisoformat(item["date"])
        market = item.get("market", {})
        if market:
            assert market.get("storefront") == storefront
            assert market.get("platform") == "iOS"
            assert market.get("category") == "Games"
        for chart in ("free", "paid"):
            rows = item.get(chart, [])
            assert isinstance(rows, list)
            if rows:
                assert 10 <= len(rows) <= 20
                ids = [str(row.get("id", "")) for row in rows]
                assert all(ids) and len(ids) == len(set(ids))
                assert all(row.get("name") for row in rows)
    return history

def main():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    required = [
        'data-chart="free"', 'data-chart="paid"', 'id="exportCsv"',
        'id="refreshData"', 'id="dateStrip"', 'id="ranking"',
        'id="advancedAnalytics"', 'id="trendGame"', 'id="sevenDayChart"',
        "function sevenDayCoverage(board)", "spotlight-steady", "spotlight-full-row", "trend-day-cover",
        'sourceType==="manual_single_page_entry"', "prefers-reduced-motion",
    ]
    for item in required:
        assert item in html, f"Homepage missing required feature: {item}"
    for retired in ("Google Play", "us-android", "Steam", "Roblox"):
        assert retired not in html, f"Retired product scope still appears: {retired}"

    product_js = (ROOT / "scripts" / "product-experience.js").read_text(encoding="utf-8")
    product_css = (ROOT / "styles" / "product-experience.css").read_text(encoding="utf-8")
    views = ['["ranking","排行榜","01"]', '["movement","排名变化","02"]', '["trend","七日趋势","03"]']
    for view in views:
        assert view in product_js, f"Missing primary view: {view}"
    assert "view-home" not in product_js and "游戏研究室" not in product_js
    assert "product-view[hidden]" in product_css and "grViewIn" in product_css
    assert "prefers-reduced-motion:reduce" in product_css
    assert "@keyframes grLineDraw" in product_css

    collector = (ROOT / "scripts" / "collect.py").read_text(encoding="utf-8")
    assert "CHART_LIMIT = 10" in collector
    assert "limit={CHART_LIMIT}/genre={GENRE_ID}" in collector
    assert "if len(apps) != CHART_LIMIT:" in collector
    py_compile.compile(str(ROOT / "scripts" / "collect.py"), doraise=True)

    latest = json.loads((ROOT / "data" / "latest-us.json").read_text(encoding="utf-8"))
    history = validate_history("history-us.json", "us")
    assert history[-1]["date"] == latest["date"]
    for chart in ("free", "paid"):
        rows = latest.get(chart, [])
        assert len(rows) == 10
        assert len({str(row["id"]) for row in rows}) == len(rows)
    print("STATIC CHECK: PASS (three views, accessible motion, Apple RSS collector, data integrity)")

if __name__ == "__main__":
    main()
