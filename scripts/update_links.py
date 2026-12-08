#!/usr/bin/env python3
"""Fetch the latest Dapenti 图卦 links from Tophub and update links.json."""
import json
import re
import urllib.request
from datetime import datetime, timezone, timedelta
from html.parser import HTMLParser
from urllib.parse import urljoin

SOURCE = "https://tophub.today/n/RrvWqNDe5z"

class Links(HTMLParser):
    def __init__(self):
        super().__init__(); self.current = None; self.parts = []; self.items = []
    def handle_starttag(self, tag, attrs):
        if tag == "a":
            attrs = dict(attrs)
            if attrs.get("href"):
                self.current = attrs["href"]; self.parts = []
    def handle_data(self, data):
        if self.current is not None: self.parts.append(data)
    def handle_endtag(self, tag):
        if tag == "a" and self.current is not None:
            title = " ".join("".join(self.parts).split())
            url = urljoin(SOURCE, self.current)
            if title.startswith("【喷嚏图卦") and "dapenti.com/blog/" in url:
                self.items.append({"title": title, "url": url})
            self.current = None; self.parts = []

request = urllib.request.Request(SOURCE, headers={"User-Agent": "Mozilla/5.0 (compatible; GitHubActions/1.0)"})
with urllib.request.urlopen(request, timeout=30) as response:
    page = response.read().decode("utf-8", "replace")
parser = Links(); parser.feed(page)
new_items = list({item["url"]: item for item in parser.items}.values())
if not new_items:
    raise SystemExit("No matching Dapenti 图卦 links found; refusing to overwrite existing data")
china_today = datetime.now(timezone(timedelta(hours=8))).strftime("%Y%m%d")
if not any(china_today in item["title"] for item in new_items):
    print(f"Today's 图卦 ({china_today}) is not available yet; keeping existing data")
    raise SystemExit(0)
try:
    with open("links.json", encoding="utf-8") as existing_file:
        existing_data = json.load(existing_file)
    old_items = existing_data.get("items", [])
except FileNotFoundError:
    existing_data = {}
    old_items = []

# Preserve older entries; for the same date, retain distinct versions while
# avoiding duplicate copies of an identical title and URL.
items = []
seen = set()
for item in new_items + old_items:
    key = (item.get("title"), item.get("url"))
    if key not in seen:
        seen.add(key)
        items.append(item)
with open("links.json", "w", encoding="utf-8") as out:
    json.dump({"source": SOURCE, "updatedAt": datetime.now(timezone.utc).isoformat(), "items": items}, out, ensure_ascii=False, indent=2)
    out.write("\n")
print(f"Updated {len(items)} links")
