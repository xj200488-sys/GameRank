#!/usr/bin/env python3
"""Static and data-integrity checks for the Steam + Roblox GameRank edition."""
import json,py_compile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def main():
    html=(ROOT/"index.html").read_text(encoding="utf-8")
    required=["data-platform=\"steam\"","data-platform=\"roblox\"","latest-'+platform+'.json",
              "DevStack","ISteamChartsService","prefers-reduced-motion","history_7d","last_week_rank"]
    missing=[x for x in required if x not in html]
    assert not missing,f"Homepage missing: {missing}"
    py_compile.compile(str(ROOT/"scripts"/"collect_platforms.py"),doraise=True)
    for platform in ("steam","roblox"):
        latest=ROOT/"data"/f"latest-{platform}.json"
        archive=ROOT/"data"/f"history-{platform}.json"
        if latest.exists() and archive.exists():
            snap=json.loads(latest.read_text(encoding="utf-8"));hist=json.loads(archive.read_text(encoding="utf-8"))
            assert 10<=len(snap["games"])<=100
            assert snap["platform"]==platform
            assert len(snap["provenance"]["sha256"])==64
            assert hist[-1]["date"]==snap["date"]
            assert len(hist)<=90
    print("STATIC CHECK: PASS (Steam/Roblox switches, source labels, responsive UI, collector syntax)")
if __name__=="__main__":main()
