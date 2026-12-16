#!/usr/bin/env python3
"""Refresh the three homepage section tiles in index.html from each section's newest post.

Run from the repo root:
  python3 scripts/home_tiles.py          rewrite the tiles
  python3 scripts/home_tiles.py --check  exit 1 if the tiles are out of date (changes nothing)

Each tile shows the section label, "Latest" and the post date, the newest post's title as the
headline (linked), the post's own meta description as the summary, a "Read it" link, and the
"Enter the ... section" link. The newest post is the file in posts/<section>/ with the latest
YYYY-MM-DD filename prefix. Safe to re-run; it only rewrites the inside of each .card-post tile.
"""
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SECTIONS = ["senior-housing", "insurance-coverage", "governance"]
LABEL = {"senior-housing": "Senior Housing", "insurance-coverage": "Insurance Coverage", "governance": "Governance"}
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December"]


def long_date(iso):
    y, m, d = map(int, iso.split("-"))
    return f"{MONTHS[m - 1]} {d}, {y}"


def newest(section):
    files = sorted(f for f in (ROOT / "posts" / section).glob("*.html") if re.match(r"\d{4}-\d{2}-\d{2}-", f.name))
    if not files:
        sys.exit(f"no posts found for {section}")
    return files[-1]


def tile(section):
    post = newest(section)
    t = post.read_text(encoding="utf-8")
    title = re.search(r'<h1 class="post-title">(.*?)</h1>', t, re.S).group(1).strip()
    desc = re.search(r'<meta name="description" content="([^"]*)"', t).group(1).strip()
    title = html.escape(html.unescape(title), quote=False)
    desc = html.escape(html.unescape(desc), quote=False)
    href = f"posts/{section}/{post.name}"
    return (
        f'\n      <div class="eyebrow">{LABEL[section]}</div>\n'
        f'      <span class="card-post-date">Latest &middot; {long_date(post.name[:10])}</span>\n'
        f'      <h3 class="card-post-title"><a href="{href}">{title}</a></h3>\n'
        f'      <p class="card-post-summary">{desc}</p>\n'
        f'      <a href="{href}" class="card-read">Read it &rarr;</a>\n'
        f'      <a href="{section}.html" class="enter">Enter the {LABEL[section]} section &rarr;</a>\n    '
    )


def main():
    check = "--check" in sys.argv[1:]
    p = ROOT / "index.html"
    s = p.read_text(encoding="utf-8")
    stale = []
    pos = 0
    for section in SECTIONS:
        start = s.find('<div class="card card-post">', pos)
        if start < 0:
            sys.exit(f"index.html: tile for {section} not found")
        inner_start = start + len('<div class="card card-post">')
        enter = s.find(f'<a href="{section}.html" class="enter">', inner_start)
        inner_end = s.find("</a>", enter) + len("</a>") if enter >= 0 else -1
        close = s.find("</div>", inner_end) if inner_end > 0 else -1
        if enter < 0 or close < 0 or '<div class="card card-post">' in s[inner_start:close]:
            sys.exit(f"index.html: tile for {section} is malformed")
        # keep the whitespace that follows the enter link, up to the closing </div>
        new = tile(section)
        if s[inner_start:close] != new:
            stale.append(section)
            s = s[:inner_start] + new + s[close:]
        pos = inner_start
    if check:
        print("tiles out of date: " + ", ".join(stale) if stale else "tiles up to date")
        sys.exit(1 if stale else 0)
    if stale:
        p.write_text(s, encoding="utf-8")
    print("updated tiles: " + ", ".join(stale) if stale else "tiles already up to date")


if __name__ == "__main__":
    main()
