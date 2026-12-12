#!/usr/bin/env python3
"""Backfill only verifiable daily China iPhone Games charts from AppWinners."""
import hashlib
import json
import os
import re
import tempfile
from datetime import datetime, timedelta
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
HISTORY = DATA / "history.json"
TZ = ZoneInfo("Asia/Shanghai")
BASE = "https://appwinners.eu/charts/ios/cn/{chart}/games/{date}"
PROVIDER = "AppWinners"
LOOKBACK_DAYS = 7


class ChartLinkParser(HTMLParser):
    """Extract ordered app links and semantic name/developer spans."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.items = []
        self.current = None
        self.span_stack = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a" and self.current is None:
            href = attrs.get("href", "")
            match = re.search(r"/app/ios/(\d+)/app(?:[/?#]|$)", href)
            if match:
                self.current = {
                    "id": match.group(1), "href": href, "attrs": attrs,
                    "text": [], "spans": {},
                }
        elif self.current is not None and tag in ("span", "div"):
            classes = attrs.get("class", "").lower().split()
            self.span_stack.append((tag, classes, []))

    def handle_data(self, data):
        if self.current is None:
            return
        self.current["text"].append(data)
        for _, _, parts in self.span_stack:
            parts.append(data)

    def handle_endtag(self, tag):
        if self.current is None:
            return
        if tag in ("span", "div") and self.span_stack:
            stack_tag, classes, parts = self.span_stack[-1]
            if stack_tag == tag:
                self.span_stack.pop()
                value = " ".join(" ".join(parts).split()).strip()
                for cls in classes:
                    self.current["spans"].setdefault(cls, []).append(value)
        elif tag == "a":
            item = self.current
            item["text"] = " ".join(" ".join(item["text"]).split()).strip()
            item["name"] = self._first_span(item["spans"], ("name", "app-name", "title"))
            item["artist"] = self._first_span(item["spans"], ("developer", "artist", "seller"))
            self.items.append(item)
            self.current = None
            self.span_stack = []

    @staticmethod
    def _first_span(spans, candidates):
        for key, values in spans.items():
            if any(candidate in key for candidate in candidates):
                value = next((v for v in values if v), "")
                if value:
                    return value
        return ""


def fetch_html(url):
    req = Request(url, headers={
        "User-Agent": "GameRank/4.3 (+https://github.com/xj200488-sys/GameRank)",
        "Accept": "text/html",
    })
    with urlopen(req, timeout=45) as response:
        return response.read().decode("utf-8", errors="replace")


def clean_fallback_name(text):
    text = re.sub(r"^\s*\d{1,3}\s*(?:(?:NEW|BACK)|(?:=|↑|↓)?\s*\d+)?\s*", "", text)
    text = re.sub(r"\s*·\s*Games\b.*$", "", text)
    return text.strip(" ·|")


def parse_chart(html, expected_date, chart, url, current_by_id):
    display_date = datetime.strptime(expected_date, "%Y-%m-%d").strftime("%d %b %Y")
    if not re.search(r"Snapshot from\s+" + re.escape(display_date), html, re.I):
        raise ValueError(f"page does not confirm snapshot date {expected_date}")
    count_match = re.search(r"Snapshot from\\s+" + re.escape(display_date) + r"\\s*·\\s*(\\d+)\\s+apps", html, re.I)
    if not count_match:
        raise ValueError("snapshot page does not expose its chart entry count")
    expected_count = int(count_match.group(1))
    if not 10 <= expected_count <= 100:
        raise ValueError(f"invalid advertised chart size: {expected_count}")
    parser = ChartLinkParser()
    parser.feed(html)
    rows = parser.items[:expected_count]
    if len(rows) != expected_count:
        raise ValueError(f"expected {expected_count} chart rows, found {len(rows)}")

    games, seen = [], set()
    for rank, row in enumerate(rows, 1):
        app_id = row["id"]
        if app_id in seen:
            raise ValueError(f"duplicate app id {app_id}")
        seen.add(app_id)
        known = current_by_id.get(app_id, {})
        name = row.get("name") or known.get("name") or row["attrs"].get("aria-label") or row["attrs"].get("title") or clean_fallback_name(row["text"])
        if not name:
            name = f"App {app_id}"
        games.append({
            "id": app_id,
            "name": name,
            "artist": row.get("artist") or known.get("artist") or "",
            "url": f"https://apps.apple.com/cn/app/id{app_id}",
            "artwork": known.get("artwork", ""),
            "category": "Games",
            "rank": rank,
        })

    observed = ""
    match = re.search(r"captured\s+(\d{1,2}\s+[A-Za-z]+\s+\d{4},\s+\d{2}:\d{2}\s+UTC)", html, re.I)
    if match:
        observed = match.group(1)
    normalized = json.dumps(games, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    provenance = {
        "source_type": "third_party_archive",
        "provider": PROVIDER,
        "endpoint": url,
        "storefront": "cn",
        "platform": "iOS",
        "category": "Games",
        "chart": "Top Free" if chart == "free" else "Top Paid",
        "observed_at": observed or expected_date,
        "retrieved_at": datetime.now(TZ).isoformat(timespec="seconds"),
        "entry_count": len(games),
        "sha256": hashlib.sha256(normalized).hexdigest(),
    }
    return games, provenance


def atomic_json(path, value):
    fd, tmp = tempfile.mkstemp(prefix=path.name, dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(value, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def main():
    history = json.loads(HISTORY.read_text(encoding="utf-8")) if HISTORY.exists() else []
    latest_path = DATA / "latest.json"
    latest = json.loads(latest_path.read_text(encoding="utf-8")) if latest_path.exists() else {}
    current_by_id = {}
    for kind in ("free", "paid"):
        for game in latest.get(kind, []):
            current_by_id[str(game.get("id", ""))] = game

    today = datetime.now(TZ).date()
    dates = [today - timedelta(days=offset) for offset in range(LOOKBACK_DAYS - 1, -1, -1)]
    by_date = {item.get("date"): item for item in history if item.get("date")}
    imported, skipped = [], []

    for chart_date in dates:
        day = chart_date.isoformat()
        existing = by_date.get(day)
        chart_data = {}
        try:
            for kind in ("free", "paid"):
                url = BASE.format(chart=kind, date=day)
                html = fetch_html(url)
                chart_data[kind] = parse_chart(html, day, kind, url, current_by_id)
        except (HTTPError, URLError, TimeoutError, ValueError) as exc:
            skipped.append(f"{day}: {exc}")
            continue

        if existing:
            # Preserve existing Apple data; attach the independent archive comparison.
            existing.setdefault("third_party_crosscheck", {})
            for kind in ("free", "paid"):
                archived_games, source = chart_data[kind]
                old_ids = {str(g.get("id")): i + 1 for i, g in enumerate(existing.get(kind, []))}
                matches = sum(1 for g in archived_games if old_ids.get(g["id"]) == g["rank"])
                source["rank_matches_with_existing"] = matches
                source["rank_compared_entries"] = len(archived_games)
                existing["third_party_crosscheck"][kind] = source
            continue

        snapshot = {
            "date": day,
            "updated_at": datetime.now(TZ).isoformat(timespec="seconds"),
            "market": {"country": "China mainland", "storefront": "cn", "platform": "iOS", "category": "Games"},
            "free": chart_data["free"][0],
            "paid": chart_data["paid"][0],
            "provenance": {"free": chart_data["free"][1], "paid": chart_data["paid"][1]},
            "snapshot_source_type": "third_party_archive",
        }
        history.append(snapshot)
        by_date[day] = snapshot
        imported.append(day)

    history.sort(key=lambda item: item.get("date", ""))
    atomic_json(HISTORY, history[-90:])
    print(f"AppWinners backfill imported {len(imported)} dates: {', '.join(imported) or 'none'}")
    print(f"AppWinners cross-checks preserved for existing dates; skipped {len(skipped)} dates.")
    for item in skipped:
        print("WARNING:", item)


if __name__ == "__main__":
    main()
