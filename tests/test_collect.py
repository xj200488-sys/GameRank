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

    def test_rejects_more_than_ten(self):
        rows = [{"id": str(i), "name": f"Game {i}", "url": f"https://apps.apple.com/app/id{i}"} for i in range(11)]
        with self.assertRaises(ValueError):
            collector.validate_chart(rows, "paid")

    def test_accepts_exactly_ten_games(self):
        rows = self.valid()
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
        self.assertIn("/us/rss/topfreeapplications/limit=10/genre=6014/json", collector.chart_url("free", "us"))
        self.assertIn("/us/rss/toppaidapplications/limit=10/genre=6014/json", collector.chart_url("paid", "us"))

    def test_us_only_market_scope_and_history_paths(self):
        self.assertEqual(list(collector.MARKETS), ["us"])
        self.assertEqual(collector.market_paths("us")[1].name, "history-us.json")
        with self.assertRaises(ValueError):
            collector.market_paths("cn")

    def test_snapshot_records_market_provenance(self):
        source = {"provider": collector.PROVIDER, "storefront": "us"}
        snap = collector.build_snapshot("us", "2026-12-13T21:00:00+08:00", self.valid(), source, self.valid(), source)
        self.assertEqual(snap["market"]["storefront"], "us")
        self.assertEqual(snap["market"]["category"], "Games")
        self.assertEqual(snap["provenance"]["free"]["storefront"], "us")

    def test_us_collection_failure_is_reported(self):
        with patch.object(collector, "collect_market", side_effect=RuntimeError("US feed down")) as mocked:
            with self.assertRaises(RuntimeError):
                collector.main()
        self.assertEqual(mocked.call_count, 1)
        self.assertEqual(mocked.call_args.args[0], "us")

    def test_new_snapshot_normalization_keeps_top_ten(self):
        rows = [{"id": str(i), "name": f"Game {i}", "rank": i} for i in range(1, 31)]
        snap = collector.normalize_history_snapshot({"date": "2026-12-13", "free": rows, "paid": rows, "provenance": {}})
        self.assertEqual(len(snap["free"]), 10)
        self.assertEqual(snap["free"][0]["rank"], 1)
        self.assertEqual(snap["free"][-1]["rank"], 10)

    def test_history_normalization_removes_duplicate_ids(self):
        rows = [{"id": "1", "name": "Game A", "rank": 1}, {"id": "1", "name": "Duplicate", "rank": 2}]
        normalized = collector.top10_rows(rows)
        self.assertEqual(len(normalized), 1)
        self.assertEqual(normalized[0]["name"], "Game A")

    def test_collection_preserves_older_history_and_provenance(self):
        import tempfile
        old_rows = [{"id": str(i), "rank": i, "name": f"Old {i}"} for i in range(1, 21)]
        old_source = {"provider": "PastCharts", "source_type": "pastcharts_monthly_archive", "entry_count": 20, "sha256": "original-hash"}
        old = {"date": "2026-12-12", "free": old_rows, "paid": old_rows, "provenance": {"free": old_source, "paid": old_source}}
        source = {"provider": collector.PROVIDER, "source_type": "apple_official_rss", "entry_count": 10}
        with tempfile.TemporaryDirectory() as temp:
            with patch.object(collector, "DATA", Path(temp)):
                _, history_path = collector.market_paths("us")
                collector.atomic_json(history_path, [old])
                with patch.object(collector, "fetch_chart", side_effect=[(self.valid(), source), (self.valid(), source)]):
                    collector.collect_market("us", "2026-12-13T21:00:00+08:00")
                saved = json.loads(history_path.read_text(encoding="utf-8"))
        self.assertEqual(len(saved[0]["free"]), 20)
        self.assertEqual(saved[0]["provenance"]["free"], old_source)
        self.assertEqual(len(saved[-1]["free"]), 10)
        self.assertEqual(len(saved[-1]["paid"]), 10)

    def test_history_loader_rejects_corrupted_json(self):
        import tempfile
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "history.json"
            path.write_text("{not valid json", encoding="utf-8")
            with self.assertRaises(ValueError):
                collector.load_history(path)

    def test_history_loader_rejects_non_array_json(self):
        import tempfile
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "history.json"
            path.write_text("{}", encoding="utf-8")
            with self.assertRaises(ValueError):
                collector.load_history(path)

    def test_history_loader_keeps_legacy_snapshots(self):
        self.assertIn("2026-12-12", [item["date"] for item in collector.load_history(Path(__file__).parents[1] / "data" / "history.json")])


if __name__ == "__main__":
    unittest.main()
