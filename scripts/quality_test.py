#!/usr/bin/env python3
"""Bounded GameRank quality checks for CN/US charts, provenance, and load."""
import concurrent.futures
import json
import statistics
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://xj200488-sys.github.io/GameRank/"
DATA = ROOT / "data"


def validate_market(latest_name, history_name, country):
    latest = json.loads((DATA / latest_name).read_text(encoding="utf-8"))
    history = json.loads((DATA / history_name).read_text(encoding="utf-8"))
    assert latest.get("updated_at"), f"{latest_name} has no updated_at"
    assert latest.get("market", {}).get("storefront") == country
    assert latest.get("market", {}).get("category") == "Games"
    assert latest.get("market", {}).get("genre_id") == "6014"
    for kind in ("free", "paid"):
        games = latest.get(kind)
        assert isinstance(games, list) and 1 <= len(games) <= 100, f"{country} {kind} chart is empty or oversized"
        ids = [str(g.get("id")) for g in games]
        assert len(ids) == len(set(ids)), f"{country} {kind} chart contains duplicate IDs"
        for game in games:
            assert game.get("name"), f"{country} {kind} chart has a game without a name"
            assert str(game.get("url", "")).startswith("https://apps.apple.com/"), "Invalid App Store URL"
            assert str(game.get("artwork", "")).startswith("https://"), "Invalid artwork URL"
        source = latest["provenance"][kind]
        assert source["provider"] == "Apple App Store RSS"
        assert source["source_type"] == "apple_official_rss"
        assert source["storefront"] == country
        assert source["device"] == "iPhone"
        assert source["genre_id"] == "6014"
        assert source["entry_count"] == len(games)
        assert len(source["sha256"]) == 64
    assert isinstance(history, list) and history, f"{history_name} is empty"
    assert len(history) <= 90
    assert history[-1].get("date") == latest["updated_at"][:10]
    return {"market": country, "free": len(latest["free"]), "paid": len(latest["paid"]), "history_days": len(history)}


def check_data():
    return [
        validate_market("latest.json", "history.json", "cn"),
        validate_market("latest-us.json", "history-us.json", "us"),
    ]


def fetch_once(url):
    start = time.perf_counter()
    req = urllib.request.Request(url, headers={"User-Agent": "GameRank-QA/1.0", "Cache-Control": "no-cache"})
    with urllib.request.urlopen(req, timeout=20) as response:
        body = response.read()
        elapsed = (time.perf_counter() - start) * 1000
        return response.status, len(body), elapsed


def bounded_load_test():
    targets = [SITE, SITE + "data/latest.json", SITE + "data/latest-us.json"]
    jobs = targets * 34  # 102 total GET requests, max 5 in flight.
    samples = []
    failures = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        futures = [pool.submit(fetch_once, url) for url in jobs]
        for future in concurrent.futures.as_completed(futures):
            try:
                status, size, elapsed = future.result()
                if status != 200 or size == 0:
                    failures.append(f"HTTP {status}, {size} bytes")
                samples.append(elapsed)
            except Exception as exc:
                failures.append(str(exc))
    ordered = sorted(samples)
    p95 = ordered[min(len(ordered)-1, int(len(ordered)*0.95))] if ordered else None
    return {"requests": len(jobs), "success": len(samples)-len(failures), "failures": failures[:5],
            "avg_ms": round(statistics.mean(samples), 1) if samples else None,
            "p95_ms": round(p95, 1) if p95 is not None else None,
            "max_ms": round(max(samples), 1) if samples else None}


def main():
    data_result = check_data()
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    required = ["data-market=\"cn\"", "data-market=\"us\"", "data-kind=\"free\"",
                "data-kind=\"paid\"", "conic-gradient", "genreColors", "data-genre",
                "class=\"micro\"", "prefers-reduced-motion", "latest'+suffix+'.json"]
    missing = [token for token in required if token not in html]
    assert not missing, f"Homepage missing expected features: {missing}"
    py_compile = __import__("py_compile")
    py_compile.compile(str(ROOT / "scripts" / "collect.py"), doraise=True)
    print("DATA CHECK:", json.dumps(data_result, ensure_ascii=False))
    print("STATIC CHECK: PASS (CN/US switch, both charts, provenance, reduced-motion support, collector syntax)")
    load = bounded_load_test()
    print("LIGHT LOAD TEST:", json.dumps(load, ensure_ascii=False))
    if load["failures"] or load["success"] != load["requests"]:
        raise SystemExit("Light load test failed")
    print("QUALITY CHECKS: PASS")


if __name__ == "__main__":
    main()
