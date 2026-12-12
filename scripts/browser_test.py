#!/usr/bin/env python3
"""Dependency-free homepage smoke test for the Steam + Roblox dashboard."""
from html.parser import HTMLParser
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class PageCheck(HTMLParser):
    def __init__(self):super().__init__();self.ids=set();self.platforms=set()
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if a.get("id"):self.ids.add(a["id"])
        if a.get("data-platform"):self.platforms.add(a["data-platform"])
def main():
    page=PageCheck();page.feed((ROOT/"index.html").read_text(encoding="utf-8"))
    expected={"status","metrics","ranking","insights","dateLabel","search","sort","more","backdrop"}
    assert expected<=page.ids,f"Missing UI elements: {expected-page.ids}"
    assert {"steam","roblox"}<=page.platforms,f"Missing platform switches: {page.platforms}"
    print({"platforms":sorted(page.platforms),"required_elements":len(expected),"result":"PASS"})
if __name__=="__main__":main()
