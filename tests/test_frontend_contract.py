import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).parents[1]


class FrontendContractTests(unittest.TestCase):
    def test_page_targets_only_the_two_wechat_charts(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn('data-chart="bestseller"', html)
        self.assertIn('data-chart="most_played"', html)
        self.assertIn('id="datePicker"', html)
        self.assertNotIn('data-board="us-ios"', html)
        self.assertNotIn('data-chart="free"', html)
        self.assertNotIn('data-chart="paid"', html)

    def test_top10_and_data_integrity_copy(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        for phrase in ("TOP 10", "畅销榜", "畅玩榜", "不伪造历史排名", "等待已授权的数据源"):
            self.assertIn(phrase, html)
        self.assertIn("slice(0,10)", html)
        self.assertIn("data/wechat/latest.json", html)
        self.assertIn("data/wechat/daily/", html)

    def test_empty_data_is_not_replaced_with_demo_rankings(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn("该日期没有可验证的榜单快照", html)
        self.assertIn("暂无已验证数据", html)
        self.assertIn("不绕过付费限制", html)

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
