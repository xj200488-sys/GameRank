import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).parents[1]


class FrontendContractTests(unittest.TestCase):
    def test_page_has_two_app_store_markets_and_free_paid_switch(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn('data-board="us-ios"', html)
        self.assertIn('data-board="cn-ios"', html)
        self.assertIn('data-chart="free"', html)
        self.assertIn('data-chart="paid"', html)
        self.assertNotIn("Google Play", html)
        self.assertNotIn("us-android", html)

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
            "https://appwinners.eu/charts/ios/",
            "GameRank 暂不批量复制其完整榜单",
            "daydot",
        ):
            self.assertIn(feature, html)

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
