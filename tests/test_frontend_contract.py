import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).parents[1]


class FrontendContractTests(unittest.TestCase):
    def test_page_is_us_only_with_free_paid_switch(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn('data-board="us-ios"', html)
        self.assertNotIn('data-board="cn-ios"', html)
        self.assertIn('data-chart="free"', html)
        self.assertIn('data-chart="paid"', html)
        self.assertNotIn("Google Play", html)
        self.assertNotIn("us-android", html)
        self.assertNotIn("中国大陆", html)

    def test_analytics_controls_and_transparency_are_present(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        for feature in (
            'id="movementFilter"',
            'id="exportCsv"',
            'id="refreshData"',
            "历史排名趋势",
            "SHA-256",
            "PastCharts 月度 CSV 归档",
            "来源说明",
            "AppWinners 原始历史归档",
            "/charts/ios/us/free/games/archive",
            "/charts/ios/us/paid/all/archive",
            "授权说明：仅人工核验单页，不批量复制完整榜单。",
            "daydot",
        ):
            self.assertIn(feature, html)

    def test_top_10_scope_is_consistent(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        collector = (ROOT / "scripts" / "collect.py").read_text(encoding="utf-8")
        self.assertIn(".slice(0,10)", html)
        self.assertIn("limit={CHART_LIMIT}/genre={GENRE_ID}", collector)
        self.assertIn("if len(apps) != CHART_LIMIT:", collector)
        self.assertIn("真实展示条目 / Top 10", html)
        self.assertIn(".slice(0,10)", html)
        self.assertIn('sourceType==="manual_single_page_entry"', html)
        self.assertIn("function sevenDayCoverage(board)", html)
        self.assertIn("新进 Top 10", html)
        self.assertIn("const selected=S.selected;S.chart=b.dataset.chart", html)
        self.assertNotIn('id="more"', html)

    def test_history_remains_visible_when_latest_file_is_unavailable(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn('fetch(cfg.latest,{cache:"no-store"}).catch(()=>null)', html)
        self.assertIn('fetch(cfg.history,{cache:"no-store"}).catch(()=>null)', html)
        self.assertIn('if(!ordered.length)throw new Error("latest and history are unavailable or empty")', html)
        self.assertIn('latest:latest||ordered.at(-1)', html)

    def test_page_javascript_parses(self):
        node = shutil.which("node")
        if not node:
            self.skipTest("Node.js is not installed")
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        scripts = re.findall(r"<script>(.*?)</script>", html, flags=re.S)
        self.assertTrue(scripts)
        with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8") as source:
            source.write("\n".join(scripts))
            source.flush()
            result = subprocess.run([node, "--check", source.name], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
