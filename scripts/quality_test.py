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
        if market:
            assert market.get("storefront") == storefront, f"{filename}: wrong storefront"
            assert market.get("platform") == "iOS", f"{filename}: wrong platform"
            assert market.get("category") == "Games", f"{filename}: wrong category"
        for chart in ("free", "paid"):
            rows = item.get(chart, [])
            assert isinstance(rows, list), f"{filename} {item['date']} {chart}: not a list"
            if rows:
                assert 10 <= len(rows) <= 20, f"{filename} {item['date']} {chart}: invalid row count"
                ids = [str(row.get("id", "")) for row in rows]
                assert all(ids) and len(ids) == len(set(ids)), f"{filename} {item['date']} {chart}: invalid IDs"
                assert all(row.get("name") for row in rows), f"{filename} {item['date']} {chart}: missing name"
    return history


def main():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    required = [
        'data-chart="free"', 'data-chart="paid"',
        'id="exportCsv"', 'id="refreshData"', 'id="topPodium"', 'data-view="movement"', 'data-view="compare"',
        "SHA-256", "prefers-reduced-motion",
        'id="dateStrip"', "date-chip", "scroll-snap-type:x proximity",
        "sourceType===\"manual_single_page_entry\"",
        "function sevenDayCoverage(board)",
        "新进 Top 10",
        "类型趋势观察", "function genreOf(g)", "function genreStats(snap)",
        "function renderGenreTrends(snap)", "角色扮演 RPG", "待识别",
        ".up{color:var(--red)}", ".down{color:var(--green)}", "↑ ", "↓ ",
        
    ]
    missing = [item for item in required if item not in html]
    assert not missing, f"Homepage missing current product features: {missing}"
    assert "↑ +" not in html and "↓ -" not in html, "Rank movement must use absolute numbers without plus/minus signs"
    assert "m.value+'</small>" in html and "Math.abs(m.value)+'</small>" in html, "Rank movement labels must show direction and unsigned values"
    assert "— 持平" not in html, "Flat rank movement should not display text"
    for retired in ("Google Play", "us-android", "Steam", "Roblox"):
        assert retired not in html, f"Retired product scope still appears in homepage: {retired}"

    product_js = (ROOT / "scripts" / "product-experience.js").read_text(encoding="utf-8")
    product_css = (ROOT / "styles" / "product-experience.css").read_text(encoding="utf-8")
    assert '["home","今日概览","01"]' in product_js and '["lab","游戏研究室","04"]' in product_js
    assert "function renderRace()" in product_js and "function renderHome()" in product_js
    assert "setInterval" in product_js and "clearInterval" in product_js
    assert ".product-view[hidden]" in product_css and "prefers-reduced-motion" in product_css

    # The only automated chart collector is the official Apple RSS client.
    collector = (ROOT / "scripts" / "collect.py").read_text(encoding="utf-8")
    assert "CHART_LIMIT = 10" in collector, "daily collector must request Top 10"
    assert "limit={CHART_LIMIT}/genre={GENRE_ID}" in collector, "Apple RSS URL must use the Top 10 cap"
    assert "if len(apps) != CHART_LIMIT:" in collector, "new daily snapshots must contain exactly 10 games"
    assert ".slice(0,10)" in html, "the page must display only Top 10 entries"
    py_compile.compile(str(ROOT / "scripts" / "collect.py"), doraise=True)

    latest = json.loads((ROOT / "data" / "latest-us.json").read_text(encoding="utf-8"))
    history = validate_history("history-us.json", "us")
    assert history[-1]["date"] == latest["date"], "latest/history mismatch"
    for chart in ("free", "paid"):
        rows = latest.get(chart, [])
        assert len(rows) == 10, f"latest {chart}: expected exactly 10 current entries"
        assert len({str(row["id"]) for row in rows}) == len(rows)

    print("STATIC CHECK: PASS (US iPhone charts, Apple RSS collector, current UI controls, data integrity)")


if __name__ == "__main__":
    main()
