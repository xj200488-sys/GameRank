import json
import unittest
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).parents[1]


class HistoricalDataIntegrityTests(unittest.TestCase):
    def check_history(self, filename, storefront):
        path = ROOT / "data" / filename
        history = json.loads(path.read_text(encoding="utf-8"))
        self.assertIsInstance(history, list)
        dates = [item.get("date") for item in history]
        self.assertEqual(dates, sorted(set(dates)), f"{filename}: dates must be unique and sorted")
        for item in history:
            date.fromisoformat(item["date"])
            market = item.get("market", {})
            if market:
                self.assertEqual(market.get("storefront"), storefront)
                self.assertEqual(market.get("platform"), "iOS")
                self.assertEqual(market.get("category"), "Games")
            for chart in ("free", "paid"):
                rows = item.get(chart, [])
                self.assertIsInstance(rows, list)
                if rows:
                    self.assertGreaterEqual(len(rows), 10)
                    self.assertLessEqual(len(rows), 20)
                    ids = [str(row.get("id", "")) for row in rows]
                    self.assertTrue(all(ids))
                    self.assertEqual(len(ids), len(set(ids)), f"{filename} {item['date']} {chart}: duplicate IDs")
                    ranks = [row.get("rank") for row in rows]
                    self.assertTrue(all(isinstance(rank, int) and rank > 0 for rank in ranks))
                    self.assertEqual(len(ranks), len(set(ranks)), f"{filename} {item['date']} {chart}: duplicate ranks")
                    self.assertTrue(all(row.get("name") for row in rows))

    def test_china_history_is_valid(self):
        self.check_history("history.json", "cn")

    def test_us_history_is_valid(self):
        self.check_history("history-us.json", "us")

    def test_latest_seven_calendar_days_have_both_top10_charts(self):
        history = json.loads((ROOT / "data" / "history-us.json").read_text(encoding="utf-8"))
        self.assertTrue(history)
        by_date = {item["date"]: item for item in history}
        latest_date = date.fromisoformat(history[-1]["date"])
        required_dates = [
            (latest_date - timedelta(days=offset)).isoformat()
            for offset in reversed(range(7))
        ]
        for day in required_dates:
            self.assertIn(day, by_date, f"Missing calendar date: {day}")
            snapshot = by_date[day]
            for chart in ("free", "paid"):
                rows = snapshot.get(chart, [])
                self.assertGreaterEqual(
                    len(rows), 10,
                    f"{day} {chart}: seven-day assignment coverage requires at least 10 rows"
                )
                ids = [str(row.get("id", "")) for row in rows]
                ranks = [row.get("rank") for row in rows]
                self.assertEqual(len(ids), len(set(ids)), f"{day} {chart}: duplicate IDs")
                self.assertEqual(len(ranks), len(set(ranks)), f"{day} {chart}: duplicate ranks")

    def test_pastcharts_monthly_snapshots_keep_auditable_provenance(self):
        history = json.loads((ROOT / "data" / "history-us.json").read_text(encoding="utf-8"))
        monthly = [
            item
            for item in history
            if item.get("provenance", {}).get("free", {}).get("source_type") == "pastcharts_monthly_archive"
        ]
        self.assertGreaterEqual(len(monthly), 20)
        for item in monthly:
            for chart in ("free", "paid"):
                rows = item[chart]
                source = item["provenance"][chart]
                self.assertEqual(source["provider"], "PastCharts")
                self.assertEqual(source["source_type"], "pastcharts_monthly_archive")
                self.assertTrue(source["endpoint"].endswith(".csv.gz"))
                self.assertEqual(source["entry_count"], len(rows))
                self.assertEqual(len(source["sha256"]), 64)

    def test_latest_files_match_latest_history_dates(self):
        for latest_name, history_name in (("latest.json", "history.json"), ("latest-us.json", "history-us.json")):
            latest = json.loads((ROOT / "data" / latest_name).read_text(encoding="utf-8"))
            history = json.loads((ROOT / "data" / history_name).read_text(encoding="utf-8"))
            self.assertTrue(history)
            self.assertEqual(latest["date"], history[-1]["date"])


if __name__ == "__main__":
    unittest.main()
