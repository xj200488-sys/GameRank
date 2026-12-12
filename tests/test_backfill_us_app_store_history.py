import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "us_app_store_backfill",
    Path(__file__).parents[1] / "scripts" / "backfill_us_app_store_history.py",
)
backfill = importlib.util.module_from_spec(spec)
spec.loader.exec_module(backfill)


class USAppStoreBackfillTests(unittest.TestCase):
    def payload(self):
        return {
            "store": "App Store", "country": "us", "chart": "free",
            "category": "Games", "date": "2026-12-12",
            "apps": [{"rank": i, "id": str(1000+i), "name": f"Game {i}", "developer": "Studio"} for i in range(1, 21)],
        }

    def test_normalizes_games(self):
        rows=backfill.normalize(self.payload(),"2026-12-12")
        self.assertEqual(len(rows),20)
        self.assertEqual(rows[0]["id"],"1001")
        self.assertEqual(rows[0]["artist"],"Studio")

    def test_rejects_non_games_category(self):
        data=self.payload();data["category"]="All"
        with self.assertRaises(ValueError): backfill.normalize(data,"2026-12-12")

    def test_rejects_duplicate_ids(self):
        data=self.payload();data["apps"][1]["id"]=data["apps"][0]["id"]
        with self.assertRaises(ValueError): backfill.normalize(data,"2026-12-12")

    def test_normalizes_monthly_csv_for_free_and_paid(self):
        rows = []
        for chart in ("Top Free", "Top Paid"):
            for rank in range(1, 21):
                rows.append({
                    "date": "2026-12-12", "chart": chart, "category": "Games",
                    "rank": str(rank), "app_id": str(2000 + rank),
                    "name": f"{chart} Game {rank}", "developer": "Studio",
                })
        free = backfill.normalize_monthly(rows, "2026-12-12", "free")
        paid = backfill.normalize_monthly(rows, "2026-12-12", "paid")
        self.assertEqual(len(free), 20)
        self.assertEqual(len(paid), 20)
        self.assertEqual(free[0]["rank"], 1)
        self.assertEqual(paid[0]["name"], "Top Paid Game 1")

    def test_monthly_csv_rejects_duplicate_app_ids(self):
        rows = [{
            "date": "2026-12-12", "chart": "Top Free", "category": "Games",
            "rank": str(rank), "app_id": "same", "name": f"Game {rank}",
        } for rank in range(1, 11)]
        with self.assertRaises(ValueError):
            backfill.normalize_monthly(rows, "2026-12-12", "free")

    def test_monthly_csv_ignores_other_categories_and_dates(self):
        rows = [{
            "date": "2026-12-11", "chart": "Top Free", "category": "Games",
            "rank": str(rank), "app_id": str(rank), "name": f"Game {rank}",
        } for rank in range(1, 11)]
        with self.assertRaises(ValueError):
            backfill.normalize_monthly(rows, "2026-12-12", "free")

    def test_snapshot_has_pastcharts_provenance(self):
        rows=backfill.normalize(self.payload(),"2026-12-12")
        snap=backfill.make_snapshot("2026-12-12",rows,"https://pastcharts.com/chart","2026-12-13T00:00:00Z")
        self.assertEqual(snap["provenance"]["free"]["provider"],"PastCharts")
        self.assertEqual(len(snap["free"]),20)


if __name__=="__main__": unittest.main()
