#!/usr/bin/env python3
"""Static checks for the WeChat mini-game Top 10 edition."""
import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    required = [
        'data-chart="bestseller"', 'data-chart="most_played"',
        'id="datePicker"', 'id="ranking"', 'id="snapshotTime"',
        "WECHAT MINI GAME CHARTS", "TOP 10",
        "畅销榜", "畅玩榜", "不伪造历史排名",
        "prefers-reduced-motion", 'data/wechat/latest.json',
        'data/wechat/daily/',
    ]
    missing = [item for item in required if item not in html]
    assert not missing, f"Homepage missing WeChat product features: {missing}"
    for retired in ("data-board=\"us-ios\"", "data-chart=\"free\"", "data-chart=\"paid\""):
        assert retired not in html, f"Retired App Store scope remains: {retired}"

    data_dir = ROOT / "data" / "wechat"
    if (data_dir / "latest.json").exists():
        latest = json.loads((data_dir / "latest.json").read_text(encoding="utf-8"))
        assert latest.get("schema_version") == 1
        assert latest.get("status") == "verified"
        assert isinstance(latest.get("charts"), dict)
        for chart in ("bestseller", "most_played"):
            rows = latest["charts"].get(chart)
            assert isinstance(rows, list) and len(rows) <= 10
            ranks = [int(row["rank"]) for row in rows]
            assert ranks == sorted(set(ranks)) and all(1 <= rank <= 10 for rank in ranks)
            assert all(row.get("name") for row in rows)
        date.fromisoformat(latest["date"])

    scripts = re.findall(r"<script>(.*?)</script>", html, flags=re.S)
    assert scripts and "function load(date)" in scripts[0]
    assert "data/wechat/latest.json" in scripts[0]
    assert "slice(0,10)" in scripts[0]
    print("STATIC CHECK: PASS (WeChat two-chart scope, Top 10 UI, empty-state integrity, snapshot contract)")


if __name__ == "__main__":
    main()
