import importlib.util
import json
import unittest
from unittest.mock import patch
from pathlib import Path

spec = importlib.util.spec_from_file_location("collector", Path(__file__).parents[1] / "scripts" / "collect.py")
collector = importlib.util.module_from_spec(spec)
spec.loader.exec_module(collector)


class ChartValidationTests(unittest.TestCase):
    def valid(self):
        return [{"id": str(i), "name": f"Game {i}", "url": f"https://apps.apple.com/app/id{i}"} for i in range(10)]

    def test_accepts_valid_chart(self):
        collector.validate_chart(self.valid(), "free")

    def test_rejects_short_chart(self):
        with self.assertRaises(ValueError):
            collector.validate_chart(self.valid()[:9], "free")

    def test_rejects_more_than_twenty(self):
        rows = [{"id": str(i), "name": f"Game {i}", "url": f"https://apps.apple.com/app/id{i}"} for i in range(30)]
        with self.assertRaises(ValueError):
            collector.validate_chart(rows, "paid")

    def test_accepts_exactly_twenty_games(self):
        rows = [{"id": str(i), "name": f"Game {i}", "url": f"https://apps.apple.com/app/id{i}"} for i in range(20)]
        collector.validate_chart(rows, "free")

    def test_rejects_duplicate_ids(self):
        rows = self.valid()
        rows[-1]["id"] = rows[0]["id"]
        with self.assertRaises(ValueError):
            collector.validate_chart(rows, "paid")

    def test_rejects_missing_id(self):
        rows = self.valid()
        rows[0]["id"] = ""
        with self.assertRaises(ValueError):
            collector.validate_chart(rows, "free")

    def test_rejects_invalid_store_url(self):
        rows = self.valid()
        rows[0]["url"] = "http://example.com"
        with self.assertRaises(ValueError):
            collector.validate_chart(rows, "free")

    def test_chart_urls_are_explicit_games_feeds(self):
        self.assertIn("/cn/rss/topfreeapplications/limit=20/genre=6014/json", collector.chart_url("free", "cn"))
        self.assertIn("/cn/rss/toppaidapplications/limit=20/genre=6014/json", collector.chart_url("paid", "cn"))
        self.assertIn("/us/rss/topfreeapplications/limit=20/genre=6014/json", collector.chart_url("free", "us"))
        self.assertIn("/us/rss/toppaidapplications/limit=20/genre=6014/json", collector.chart_url("paid", "us"))

    def test_separate_market_history_paths(self):
        self.assertEqual(collector.market_paths("cn")[1].name, "history.json")
        self.assertEqual(collector.market_paths("us")[1].name, "history-us.json")

    def test_snapshot_records_market_provenance(self):
        source = {"provider": collector.PROVIDER, "storefront": "us"}
        snap = collector.build_snapshot("us", "2026-12-13T21:00:00+08:00", self.valid(), source, self.valid(), source)
        self.assertEqual(snap["market"]["storefront"], "us")
        self.assertEqual(snap["market"]["category"], "Games")
        self.assertEqual(snap["provenance"]["free"]["storefront"], "us")

    def test_one_market_failure_does_not_skip_the_other(self):
        with patch.object(collector, "collect_market", side_effect=[RuntimeError("US feed down"), None]) as mocked:
            with self.assertRaises(RuntimeError):
                collector.main()
        self.assertEqual(mocked.call_count, 2)
        self.assertEqual([call.args[0] for call in mocked.call_args_list], ["cn", "us"])

    def test_history_snapshots_are_normalized_to_top_twenty(self):
        rows = [{"id": str(i), "name": f"Game {i}", "rank": i} for i in range(1, 31)]
        snap = collector.normalize_history_snapshot({"date": "2026-12-13", "free": rows, "paid": rows, "provenance": {}})
        self.assertEqual(len(snap["free"]), 20)
        self.assertEqual(snap["free"][0]["rank"], 1)
        self.assertEqual(snap["free"][-1]["rank"], 20)

    def test_history_normalization_removes_duplicate_ids(self):
        rows = [{"id": "1", "name": "Game A", "rank": 1}, {"id": "1", "name": "Duplicate", "rank": 2}]
        normalized = collector.top20_rows(rows)
        self.assertEqual(len(normalized), 1)
        self.assertEqual(normalized[0]["name"], "Game A")

    def test_history_loader_keeps_legacy_snapshots(self):
        self.assertIn("2026-12-12", [item["date"] for item in collector.load_history(Path(__file__).parents[1] / "data" / "history.json")])


if __name__ == "__main__":
    unittest.main()
