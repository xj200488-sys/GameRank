import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).parents[1]
spec = importlib.util.spec_from_file_location(
    "backfill", ROOT / "scripts" / "backfill_us_app_store_history.py"
)
backfill = importlib.util.module_from_spec(spec)
spec.loader.exec_module(backfill)


class USFreeBackfillTests(unittest.TestCase):
    def payload(self, **overrides):
        value = {
            "store": "App Store",
            "country": "us",
            "chart": "free",
            "category": "Games",
            "date": "2026-12-12",
            "apps": [{"id": str(i), "name": f"Game {i}", "developer": "Studio"} for i in range(10)],
        }
        value.update(overrides)
        return value

    def test_normalizes_verified_us_free_archive(self):
        rows = backfill.normalize(self.payload(), "2026-12-12")
        self.assertEqual(len(rows), 10)
        self.assertEqual(rows[0]["id"], "0")
        self.assertTrue(rows[0]["url"].startswith("https://apps.apple.com/us/app/id"))

    def test_rejects_wrong_date(self):
        with self.assertRaises(ValueError):
            backfill.normalize(self.payload(date="2026-12-11"), "2026-12-12")

    def test_rejects_wrong_storefront_or_chart(self):
        with self.assertRaises(ValueError):
            backfill.normalize(self.payload(country="cn"), "2026-12-12")
        with self.assertRaises(ValueError):
            backfill.normalize(self.payload(chart="paid"), "2026-12-12")

    def test_rejects_duplicate_app_ids(self):
        payload = self.payload()
        payload["apps"][-1]["id"] = payload["apps"][0]["id"]
        with self.assertRaises(ValueError):
            backfill.normalize(payload, "2026-12-12")

    def test_backfill_is_explicitly_free_only_and_attributed(self):
        rows = backfill.normalize(self.payload(), "2026-12-12")
        snapshot = backfill.make_snapshot(
            "2026-12-12", rows, "https://pastcharts.com/charts/app-store/us/free/games/2026-12-12/data.json",
            "2026-12-13T00:00:00Z"
        )
        self.assertEqual(snapshot["free"], rows)
        self.assertEqual(snapshot["paid"], [])
        self.assertEqual(snapshot["provenance"]["free"]["provider"], "PastCharts")
        self.assertEqual(snapshot["provenance"]["free"]["source_type"], "pastcharts_daily_archive")


if __name__ == "__main__":
    unittest.main()
