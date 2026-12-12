import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("backfill", Path(__file__).parents[1] / "scripts" / "backfill_appwinners.py")
backfill = importlib.util.module_from_spec(spec)
spec.loader.exec_module(backfill)


class ArchiveParserTests(unittest.TestCase):
    def test_extracts_stable_app_id_and_rank_order(self):
        html = """
        <main>
          <a href="/app/ios/1234567890/app"><span class="rank">1</span><span class="name">Game One</span><span class="developer">Studio A</span></a>
          <a href="/app/ios/2345678901/app"><span class="rank">2</span><span class="name">Game Two</span><span class="developer">Studio B</span></a>
        </main>
        """
        parser = backfill.ChartLinkParser()
        parser.feed(html)
        self.assertEqual([x["id"] for x in parser.items], ["1234567890", "2345678901"])
        self.assertEqual(parser.items[0]["name"], "Game One")
        self.assertEqual(parser.items[0]["artist"], "Studio A")

    def test_fallback_name_removes_rank_and_change_marker(self):
        self.assertEqual(backfill.clean_fallback_name("1 NEW白银之城 · Games"), "白银之城")
        self.assertEqual(backfill.clean_fallback_name("12 3游戏名称 · Games"), "游戏名称")


if __name__ == "__main__":
    unittest.main()
