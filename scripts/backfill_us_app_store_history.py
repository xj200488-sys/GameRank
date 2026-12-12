#!/usr/bin/env python3
"""Backfill missing US App Store Games daily snapshots from PastCharts."""
import hashlib, json, os, tempfile, time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"data"
BASE="https://pastcharts.com/charts/app-store/us/free/games"
USER_AGENT="GameRank/1.0 (+https://github.com/xj200488-sys/GameRank)"
HISTORY_DAYS=90

def fetch(day):
    url=f"{BASE}/{day}/data.json"
    req=Request(url,headers={"User-Agent":USER_AGENT,"Accept":"application/json"})
    last_error=None
    for attempt in range(2):
        try:
            with urlopen(req,timeout=35) as response:
                return json.load(response),url
        except HTTPError as exc:
            if exc.code==404: raise FileNotFoundError(f"No archived US App Store Games chart for {day}") from exc
            last_error=exc
        except (URLError,TimeoutError,json.JSONDecodeError) as exc:
            last_error=exc
        if attempt==0: time.sleep(2)
    raise RuntimeError(f"Could not fetch {url}: {last_error}")

def normalize(payload,day):
    if not isinstance(payload,dict): raise ValueError("PastCharts response must be an object")
    if str(payload.get("store","App Store")).lower() not in ("app store","app-store"): raise ValueError("Unexpected store")
    if str(payload.get("country","us")).lower() not in ("us","united states"): raise ValueError("Unexpected country")
    if str(payload.get("chart","free")).lower() not in ("free","top free","top_free"): raise ValueError("Unexpected chart")
    if str(payload.get("category","Games")).lower() not in ("games","game"): raise ValueError("Unexpected category")
    if str(payload.get("date") or day)[:10]!=day: raise ValueError(f"Source date mismatch for {day}")
    apps=payload.get("apps")
    if not isinstance(apps,list): raise ValueError("PastCharts response is missing apps[]")
    rows=[]
    for item in apps:
        if not isinstance(item,dict): continue
        app_id=item.get("id") or item.get("app_id")
        name=item.get("name") or item.get("title")
        if not app_id or not name: continue
        rows.append({"id":str(app_id),"name":str(name),"artist":str(item.get("developer") or item.get("artist") or ""),
                     "url":f"https://apps.apple.com/us/app/id{app_id}","artwork":"","category":"Games"})
    if not 10<=len(rows)<=100: raise ValueError(f"Expected 10-100 games for {day}, received {len(rows)}")
    ids=[x["id"] for x in rows]
    if len(ids)!=len(set(ids)): raise ValueError(f"Duplicate app IDs for {day}")
    return rows

def make_snapshot(day,rows,url,fetched_at):
    canonical=json.dumps(rows,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode("utf-8")
    return {"date":day,"updated_at":fetched_at,
      "market":{"country":"United States","country_code":"us","storefront":"us","platform":"iOS","device":"iPhone","category":"Games","genre_id":"6014"},
      "free":rows,"paid":[],
      "provenance":{"free":{"provider":"PastCharts","source_type":"pastcharts_daily_archive","endpoint":url,
        "storefront":"us","platform":"iOS","category":"Games","chart":"Top Free","fetched_at":fetched_at,
        "entry_count":len(rows),"sha256":hashlib.sha256(canonical).hexdigest(),
        "source_note":"Historical archive; PastCharts attribution required. Underlying Apple data remains subject to Apple's terms."}}}

def atomic_json(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(prefix=path.name,dir=path.parent)
    try:
        with os.fdopen(fd,"w",encoding="utf-8") as stream:
            json.dump(value,stream,ensure_ascii=False,indent=2);stream.write("\n")
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)

def load_history(path):
    try:
        value=json.loads(path.read_text(encoding="utf-8"));return value if isinstance(value,list) else []
    except (OSError,json.JSONDecodeError): return []

def collect():
    latest_completed=datetime.now(timezone.utc).date()-timedelta(days=1)
    fetched_at=datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00","Z")
    history_path=DATA/"history-us.json";latest_path=DATA/"latest-us.json"
    existing={x.get("date"):x for x in load_history(history_path) if x.get("date")}
    added=0
    for offset in range(7):
        day=(latest_completed-timedelta(days=offset)).isoformat()
        if day in existing: continue
        try:
            payload,url=fetch(day);rows=normalize(payload,day)
            existing[day]=make_snapshot(day,rows,url,fetched_at);added+=1
            print(f"Backfilled US App Store Games {day}: {len(rows)} entries",flush=True)
        except FileNotFoundError as exc: print(str(exc),flush=True)
        except Exception as exc: print(f"Rejected US App Store snapshot {day}: {exc}",flush=True)
    if not existing: raise RuntimeError("No US App Store history exists; nothing to save.")
    history=[existing[key] for key in sorted(existing)][-HISTORY_DAYS:]
    atomic_json(history_path,history)
    if not latest_path.exists() and history: atomic_json(latest_path,history[-1])
    print(f"US App Store history: added={added}, total_dates={len(history)}",flush=True)

if __name__=="__main__": collect()
