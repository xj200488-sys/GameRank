import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "google_play_collector",
    Path(__file__).parents[1] / "scripts" / "collect_google_play.py",
)
collector = importlib.util.module_from_spec(spec)
spec.loader.exec_module(collector)


class GooglePlayNormalizationTests(unittest.TestCase):
    def payload(self):
        return {
            "store": "Google Play",
            "country": "us",
            "chart": "free",
            "category": "Games",
            "date": "2026-12-12",
            "apps": [
                {"rank": i, "id": f"com.example.game{i}", "name": f"Game {i}", "developer": "Studio"}
                for i in range(1, 21)
            ],
        }

    def test_normalizes_top_100_fields(self):
        rows = collector.normalize(self.payload(), "2026-12-12")
        self.assertEqual(len(rows), 20)
        self.assertEqual(rows[0]["rank"], 1)
        self.assertEqual(rows[0]["id"], "com.example.game1")
        self.assertIn("play.google.com/store/apps/details", rows[0]["url"])

    def test_rejects_duplicate_ids(self):
        data = self.payload()
        data["apps"][1]["id"] = data["apps"][0]["id"]
        with self.assertRaises(ValueError):
            collector.normalize(data, "2026-12-12")

    def test_rejects_duplicate_ranks(self):
        data = self.payload()
        data["apps"][1]["rank"] = 1
        with self.assertRaises(ValueError):
            collector.normalize(data, "2026-12-12")

    def test_rejects_too_few_rows(self):
        data = self.payload()
        data["apps"] = data["apps"][:9]
        with self.assertRaises(ValueError):
            collector.normalize(data, "2026-12-12")

    def test_rejects_non_game_category(self):
        data = self.payload()
        data["category"] = "All apps"
        with self.assertRaises(ValueError):
            collector.normalize(data, "2026-12-12")

    def test_snapshot_keeps_source_provenance(self):
        rows = collector.normalize(self.payload(), "2026-12-12")
        snap = collector.snapshot_for("2026-12-12", rows, "https://pastcharts.com/example", "2026-12-13T00:00:00Z")
        self.assertEqual(snap["market"]["store"], "Google Play")
        self.assertEqual(snap["provenance"]["provider"], "PastCharts")
        self.assertEqual(snap["provenance"]["entry_count"], 20)


if __name__ == "__main__":
    unittest.main()
