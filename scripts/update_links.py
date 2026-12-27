#!/usr/bin/env python3
"""Fetch the latest Dapenti 图卦 links from Tophub and update links.json."""
import json
from html import escape
import re
import urllib.request
from datetime import datetime, timezone, timedelta
from html.parser import HTMLParser
from urllib.parse import urljoin

SOURCE = "https://tophub.today/n/RrvWqNDe5z"
PAGES = (("index.html", False), ("wx.html", True))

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

def render_item(item, index, use_wechat_url):
    url = item["url"]
    if use_wechat_url:
        url = url.replace("/blog/more-new-v5.asp", "/blog/more.asp")
    return (
        '<li class="item"><a class="link" href="{}" target="_blank" '
        'rel="noopener noreferrer"><span class="num">{:02d}</span>'
        '<span class="title">{}</span></a></li>'
    ).format(escape(url, quote=True), index, escape(item["title"]))

def format_updated_at(value):
    shanghai = timezone(timedelta(hours=8))
    updated = datetime.fromisoformat(value).astimezone(shanghai)
    return f"{updated.year}/{updated.month}/{updated.day} {updated:%H:%M:%S}"


def update_static_page(path, items, use_wechat_url, updated_at):
    with open(path, encoding="utf-8") as page_file:
        page = page_file.read()
    metadata = f'{len(items)} 篇文章 · 更新于 {format_updated_at(updated_at)}'
    page, replacements = re.subn(
        r'(<div class="meta" id="updated">).*?(</div>)',
        lambda match: match.group(1) + metadata + match.group(2),
        page,
        count=1,
    )
    if replacements != 1:
        raise SystemExit(f"Could not find metadata in {path}")
    start_marker = '<ol class="list" id="list">'
    end_marker = "</ol>"
    start = page.find(start_marker)
    end = page.find(end_marker, start + len(start_marker)) if start >= 0 else -1
    if start < 0 or end < 0:
        raise SystemExit(f"Could not find article list in {path}")
    rows = "\n" + "\n".join(
        render_item(item, index, use_wechat_url)
        for index, item in enumerate(items, 1)
    ) + "\n"
    page = page[:start + len(start_marker)] + rows + page[end:]
    with open(path, "w", encoding="utf-8") as page_file:
        page_file.write(page)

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

# Do not create a commit for a polling run that found no content changes.
if items == old_items:
    print(f"No new or changed links; keeping {len(old_items)} existing links")
    raise SystemExit(0)

updated_at = datetime.now(timezone.utc).isoformat()
with open("links.json", "w", encoding="utf-8") as out:
    json.dump({"source": SOURCE, "updatedAt": updated_at, "items": items}, out, ensure_ascii=False, indent=2)
    out.write("\n")
for path, use_wechat_url in PAGES:
    update_static_page(path, items, use_wechat_url, updated_at)
print(f"Updated {len(items)} links")
