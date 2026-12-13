import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).parents[1]


class MarketIntelligenceTests(unittest.TestCase):
    def test_analysis_script_parses_and_is_snapshot_only(self):
        script = ROOT / "scripts" / "market-intelligence.js"
        source = script.read_text(encoding="utf-8")
        self.assertIn("function miRadar(snap)", source)
        self.assertIn("function miCompare(snap)", source)
        self.assertIn("function miOpportunity(snap)", source)
        self.assertIn("miRaw(date)", source)
        self.assertNotIn("fetch(", source)
        node = shutil.which("node")
        if node:
            result = subprocess.run([node, "--check", str(script)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
