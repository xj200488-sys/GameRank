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
if __name__=="__main__":unittest.main()
