#!/usr/bin/env python3
"""Collect daily Steam and Roblox popularity snapshots with provenance."""
import hashlib,json,os,tempfile,time
from concurrent.futures import ThreadPoolExecutor,as_completed
from datetime import datetime,timezone
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError,URLError
ROOT=Path(__file__).resolve().parents[1];DATA=ROOT/"data";HISTORY_DAYS=90
UA="GameRank/6.0 (+https://github.com/xj200488-sys/GameRank)"

def get_json(url,timeout=30):
    last_error=None
    for attempt in range(3):
        try:
            req=Request(url,headers={"User-Agent":UA,"Accept":"application/json"})
            with urlopen(req,timeout=timeout) as r:return json.load(r)
        except (HTTPError,URLError,TimeoutError) as exc:
            last_error=exc
            if isinstance(exc,HTTPError) and exc.code not in (408,429,500,502,503,504):raise
            if attempt<2:time.sleep(2*(attempt+1))
    raise RuntimeError(f"API request failed after retries: {url}: {last_error}")

def sha(items):
    raw=json.dumps(items,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()
    return hashlib.sha256(raw).hexdigest()

def atomic_json(path,value):
    path.parent.mkdir(parents=True,exist_ok=True);fd,tmp=tempfile.mkstemp(prefix=path.name,dir=path.parent)
    try:
        with os.fdopen(fd,"w",encoding="utf-8") as f:json.dump(value,f,ensure_ascii=False,indent=2);f.write("\n")
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)

def load_history(path):
    try:
        value=json.loads(path.read_text(encoding="utf-8"));return value if isinstance(value,list) else []
    except (OSError,json.JSONDecodeError):return []

def steam_metadata(appid):
    try:
        payload=get_json(f"https://store.steampowered.com/api/appdetails?appids={appid}&cc=us&l=en",18)
        item=payload.get(str(appid),{}).get("data") or {}
        if not item:return {}
        genres=item.get("genres") or []
        return {"name":item.get("name"),"creator":", ".join(item.get("developers") or item.get("publishers") or []),
                "image":item.get("header_image"),"genre":", ".join(x.get("description","") for x in genres[:2]),
                "url":f"https://store.steampowered.com/app/{appid}/"}
    except Exception as e:
        print(f"Steam metadata {appid} unavailable: {e}",flush=True);return {}

def current_players(appid):
    endpoint=f"https://api.steampowered.com/ISteamUserStats/GetNumberOfCurrentPlayers/v1/?appid={appid}"
    try:
        payload=get_json(endpoint,18)
        value=payload.get("response",{}).get("player_count")
        return int(value) if value is not None else None
    except Exception as e:
        print(f"Steam current player count {appid} unavailable: {e}",flush=True)
        return None

def collect_steam(now):
    endpoint="https://api.steampowered.com/ISteamChartsService/GetMostPlayedGames/v1/"
    payload=get_json(endpoint);response=payload.get("response",{})
    ranks=response.get("ranks") or response.get("top_games") or []
    if not isinstance(ranks,list) or not 10<=len(ranks)<=100:raise ValueError("Steam chart must contain 10-100 rows")
    ids=[str(x.get("appid") or x.get("app_id") or "") for x in ranks]
    if any(not x for x in ids) or len(ids)!=len(set(ids)):raise ValueError("Steam chart has missing or duplicate app IDs")
    details={};counts={}
    with ThreadPoolExecutor(max_workers=8) as pool:
        meta_futures={pool.submit(steam_metadata,i):i for i in ids}
        count_futures={pool.submit(current_players,i):i for i in ids}
        for f in as_completed(meta_futures):details[meta_futures[f]]=f.result()
        for f in as_completed(count_futures):counts[count_futures[f]]=f.result()
    games=[]
    for i,row in enumerate(ranks,1):
        appid=str(row.get("appid") or row.get("app_id"));meta=details.get(appid,{})
        games.append({"id":appid,"rank":int(row.get("rank") or i),"name":meta.get("name") or row.get("name") or f"Steam App {appid}",
          "players":counts.get(appid),"last_week_rank":row.get("last_week_rank"),
          "creator":meta.get("creator",""),"image":meta.get("image",""),"genre":meta.get("genre",""),
          "url":meta.get("url",f"https://store.steampowered.com/app/{appid}/")})
    games.sort(key=lambda x:x["rank"])
    source={"provider":"Steam Web API / ISteamChartsService","source_type":"steam_official_most_played","endpoint":endpoint,
      "platform":"Steam PC","chart":"Most Played Games","fetched_at":now,"entry_count":len(games),"sha256":sha(games)}
    return games,source

def normalize_roblox_history(payload):
    """Normalize DevStack [unixSeconds, playing, maxInBucket] history points."""
    data=payload.get("data",payload)
    if isinstance(data,dict):points=data.get("points") or data.get("history") or data.get("samples") or []
    elif isinstance(data,list):points=data
    else:points=[]
    normalized={}
    for point in points:
        try:
            if isinstance(point,(list,tuple)) and len(point)>=2:
                stamp,playing=point[0],point[1];peak=point[2] if len(point)>2 else playing
            elif isinstance(point,dict):
                stamp=point.get("at") or point.get("timestamp") or point.get("time")
                playing=point.get("playing",point.get("players",point.get("player_count")))
                peak=point.get("maxInBucket",point.get("peak",playing))
            else:continue
            if stamp is None or playing is None:continue
            if isinstance(stamp,(int,float)) or str(stamp).isdigit():dt=datetime.fromtimestamp(float(stamp),timezone.utc)
            else:dt=datetime.fromisoformat(str(stamp).replace("Z","+00:00")).astimezone(timezone.utc)
            normalized[dt.isoformat(timespec="seconds").replace("+00:00","Z")]={"players":int(playing),"peak":int(peak if peak is not None else playing)}
        except (TypeError,ValueError,OverflowError):continue
    return [{"at":k,**normalized[k]} for k in sorted(normalized)][-200:]

def collect_roblox(now):
    endpoint="https://devstack.works/api/lists/top-playing-now?limit=100"
    payload=get_json(endpoint)
    data=payload.get("games") or payload.get("items") or payload.get("data") or payload.get("results") or []
    if isinstance(data,dict):data=data.get("games") or data.get("items") or data.get("experiences") or data.get("results") or []
    if not isinstance(data,list) or not 10<=len(data)<=100:raise ValueError("Roblox API must return 10-100 games")
    games=[]
    for i,wrapper in enumerate(data,1):
        g=wrapper.get("game") if isinstance(wrapper.get("game"),dict) else wrapper
        gid=str(g.get("universeId") or g.get("universe_id") or g.get("id") or wrapper.get("universeId") or wrapper.get("universe_id") or wrapper.get("id") or "")
        name=g.get("name") or g.get("title")
        players=g.get("playing",g.get("players",g.get("playerCount",g.get("player_count",g.get("concurrentPlayers")))))
        if not gid or not name or players is None:continue
        creator=g.get("creator") or g.get("owner") or {}
        if isinstance(creator,dict):creator=creator.get("name") or creator.get("username") or ""
        image=g.get("icon") or g.get("image") or g.get("thumbnail") or g.get("iconUrl") or ""
        url=g.get("url") or f"https://www.roblox.com/games/{g.get('placeId') or g.get('rootPlaceId') or g.get('root_place_id') or gid}/"
        games.append({"id":gid,"rank":int(wrapper.get("rank") or g.get("rank") or i),"name":name,"players":int(players),
          "creator":str(creator),"image":image,"genre":g.get("genre") or g.get("genreName") or "","url":url,"history_7d":[]})
    if not 10<=len(games)<=100:raise ValueError(f"Roblox normalized chart has {len(games)} valid rows")
    ids=[g["id"] for g in games]
    if len(ids)!=len(set(ids)):raise ValueError("Roblox chart has duplicate universe IDs")
    games.sort(key=lambda x:x["rank"])
    history_endpoint="https://devstack.works/api/game/{universeId}/history?range=7d"
    history_ok=0;history_points=0
    # DevStack fair-use guidance is about one request per second. Keep this sequential.
    for index,game in enumerate(games,1):
        try:
            time.sleep(1.05)
            history_payload=get_json(f"https://devstack.works/api/game/{game['id']}/history?range=7d",18)
            points=normalize_roblox_history(history_payload);game["history_7d"]=points
            if points:history_ok+=1;history_points+=len(points)
        except Exception as e:print(f"Roblox 7d history {game['id']} unavailable: {e}",flush=True)
        if index%20==0:print(f"Roblox history checked {index}/{len(games)}; games with history={history_ok}",flush=True)
    source={"provider":"DevStack public Roblox stats API","source_type":"third_party_roblox_public_rankings",
      "endpoint":endpoint,"platform":"Roblox","chart":"Top Playing Now","fetched_at":now,"entry_count":len(games),
      "sha256":sha(games),"attribution":"Data from DevStack (https://devstack.works/api-docs), based on public Roblox data",
      "history_endpoint":history_endpoint,"history_range":"7d hourly","history_games_with_data":history_ok,"history_points":history_points,
      "history_fetched_at":now}
    return games,source

def save(platform,games,source,now):
    snapshot={"date":now[:10],"updated_at":now,"platform":platform,"metric":"current_concurrent_players","games":games,"provenance":source}
    latest=DATA/f"latest-{platform}.json";archive=DATA/f"history-{platform}.json"
    # Keep hourly third-party history only in latest; daily archives stay compact.
    archived_games=[{k:v for k,v in game.items() if k!="history_7d"} for game in games]
    archive_snapshot={**snapshot,"games":archived_games}
    items=[x for x in load_history(archive) if x.get("date")!=snapshot["date"]]
    items.append(archive_snapshot);items.sort(key=lambda x:x["date"])
    atomic_json(latest,snapshot);atomic_json(archive,items[-HISTORY_DAYS:])
    print(f"Saved {platform}: {len(games)} games, {len(items[-HISTORY_DAYS:])} snapshots; sha256={source['sha256']}",flush=True)

def main():
    now=datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00","Z")
    steam,steam_source=collect_steam(now);roblox,roblox_source=collect_roblox(now)
    save("steam",steam,steam_source,now);save("roblox",roblox,roblox_source,now)
if __name__=="__main__":main()
