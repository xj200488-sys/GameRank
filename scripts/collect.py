#!/usr/bin/env python3
"""Collect and validate daily Apple China App Store Games chart snapshots."""
import json, os, tempfile, time
from datetime import datetime, timezone, timedelta
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"data"
TZ=timezone(timedelta(hours=8))
GENRE_ID="6014"
BASE="https://itunes.apple.com/cn/rss"

def validate_chart(apps, kind):
    if len(apps)<10: raise ValueError(f"{kind}: fewer than 10 games")
    ids=[x.get("id") for x in apps]
    if any(not x for x in ids): raise ValueError(f"{kind}: missing game ID")
    if len(ids)!=len(set(ids)): raise ValueError(f"{kind}: duplicate game IDs")
    for game in apps:
        if not game.get("name") or not game.get("url","").startswith("https://apps.apple.com/"):
            raise ValueError(f"{kind}: invalid name or App Store URL for {game.get('id')}")

def fetch_chart(kind):
    slug="topfreeapplications" if kind=="free" else "toppaidapplications"
    url=f"{BASE}/{slug}/limit=100/genre={GENRE_ID}/json"
    last_error=None
    for attempt in range(1,4):
        try:
            req=Request(url,headers={"User-Agent":"GameRank/2.0","Accept":"application/json"})
            with urlopen(req,timeout=45) as response: payload=json.load(response)
            entries=payload.get("feed",{}).get("entry",[])
            if len(entries)<10: raise ValueError(f"Apple returned only {len(entries)} {kind} games")
            apps=[]
            for entry in entries:
                images=entry.get("im:image",[])
                links=entry.get("link") or []
                app_id=entry.get("id",{}).get("attributes",{}).get("im:id")
                app_url=next((x.get("attributes",{}).get("href","") for x in links if isinstance(x,dict) and str(x.get("attributes",{}).get("href","")).startswith("https://apps.apple.com/")),"")
                apps.append({"id":str(app_id) if app_id else "","name":entry.get("im:name",{}).get("label",""),"artist":entry.get("im:artist",{}).get("label",""),"url":app_url,"artwork":images[-1].get("label","") if images else "","category":entry.get("category",{}).get("attributes",{}).get("label","游戏")})
            validate_chart(apps,kind)
            return apps
        except (TimeoutError,URLError,HTTPError,json.JSONDecodeError,ValueError) as exc:
            last_error=exc
            print(f"{kind} attempt {attempt}/3 failed: {exc}",flush=True)
            if attempt<3: time.sleep(attempt*5)
    raise RuntimeError(f"Could not fetch {kind} chart: {last_error}")

def atomic_json(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(prefix=path.name,dir=path.parent)
    try:
        with os.fdopen(fd,"w",encoding="utf-8") as stream:
            json.dump(value,stream,ensure_ascii=False,indent=2)
            stream.write("\n")
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)

def main():
    now=datetime.now(TZ).isoformat(timespec="seconds")
    free,paid=fetch_chart("free"),fetch_chart("paid")
    snapshot={"date":now[:10],"updated_at":now,"free":free,"paid":paid}
    history_path=DATA/"history.json"
    try:
        history=json.loads(history_path.read_text(encoding="utf-8"))
        if not isinstance(history,list): history=[]
    except (FileNotFoundError,json.JSONDecodeError): history=[]
    history=[x for x in history if x.get("date")!=snapshot["date"]]
    history.append(snapshot)
    history.sort(key=lambda x:x.get("date",""))
    history=history[-30:]
    atomic_json(DATA/"latest.json",snapshot)
    atomic_json(history_path,history)
    print(f"Validated and saved {len(free)} free + {len(paid)} paid games; {len(history)} real snapshot days.",flush=True)

if __name__=="__main__": main()
