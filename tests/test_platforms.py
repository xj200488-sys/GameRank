import importlib.util,unittest
from pathlib import Path
spec=importlib.util.spec_from_file_location("platform_collector",Path(__file__).parents[1]/"scripts"/"collect_platforms.py")
collector=importlib.util.module_from_spec(spec);spec.loader.exec_module(collector)
class PlatformCollectorTests(unittest.TestCase):
    def test_sha_is_stable(self):
        rows=[{"id":"1","name":"Game"}]
        self.assertEqual(collector.sha(rows),collector.sha(rows));self.assertEqual(len(collector.sha(rows)),64)
    def test_platform_paths_are_scoped(self):
        self.assertTrue(str(collector.DATA/"latest-steam.json").endswith("latest-steam.json"))
        self.assertTrue(str(collector.DATA/"history-roblox.json").endswith("history-roblox.json"))
    def test_roblox_history_array_points(self):
        points=collector.normalize_roblox_history({"points":[[1797000000,1200,1500],[1797003600,1300,1600]]})
        self.assertEqual(len(points),2);self.assertEqual(points[0]["players"],1200);self.assertEqual(points[1]["peak"],1600)
        self.assertTrue(points[0]["at"].endswith("Z"))
    def test_roblox_history_dict_points_and_deduplication(self):
        points=collector.normalize_roblox_history({"data":{"points":[
            {"at":"2026-12-12T10:00:00Z","playing":500,"maxInBucket":600},
            {"at":"2026-12-12T10:00:00Z","playing":550,"maxInBucket":650},{"at":"bad","playing":1}]}})
        self.assertEqual(len(points),1);self.assertEqual(points[0]["players"],550);self.assertEqual(points[0]["peak"],650)
if __name__=="__main__":unittest.main()
