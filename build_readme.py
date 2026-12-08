#!/usr/bin/env python3
"""
Build an awesome-list README of HTML/browser games built with AI.

Fallback chain (per task instructions):
  1. Scrape Reddit for "built HTML games with AI" posts  -> REDDIT RETURNS 403
  2. Use redlib                                            -> cannot install (PyPI SSL), needs API creds
  3. Scrape other awesome lists on GitHub                  -> USED (this script)

Sources scraped:
  - https://github.com/aviaryan/awesome-ai-games
  - https://github.com/ummydev/awesome-ai-games
Plus a few standalone AI-built HTML game repos found via GitHub search.
"""

import re
import html
from collections import OrderedDict
from urllib.request import Request, urlopen

RAW = "https://raw.githubusercontent.com/{repo}/{branch}/README.md"

SOURCES = [
    ("aviaryan/awesome-ai-games", "main", "aviaryan/awesome-ai-games"),
    ("ummydev/awesome-ai-games", "main", "ummydev/awesome-ai-games"),
]

STANDALONE_REPOS = [
    {
        "name": "Ashgrove: Undead Siege",
        "url": "https://github.com/springer7217/ashgrove-undead-siege",
        "desc": "Multiplayer zombie FPS in the browser. Originally a single-file HTML game built with AI assistance.",
        "maker": "springer7217",
        "model": "AI assistance",
        "source": "GitHub search (html game built with ai)",
    },
    {
        "name": "Gunqi",
        "url": "https://github.com/hooay233/Gunqi",
        "desc": "AI-Generated HTML game.",
        "maker": "hooay233",
        "model": "AI-generated",
        "source": "GitHub search (ai generated html game)",
    },
    {
        "name": "Neon Asteroid Shooter",
        "url": "https://github.com/Amirhossein36-dot/NeonAsteroidShooter-Game",
        "desc": "An AI generated HTML game!",
        "maker": "Amirhossein36-dot",
        "model": "AI-generated",
        "source": "GitHub search (ai generated html game)",
    },
]


def fetch(url):
    req = Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", errors="replace")


def clean(desc):
    desc = re.sub(r"<[^>]+>", " ", desc)
    desc = html.unescape(desc)
    desc = re.sub(r"\s+", " ", desc).strip()
    return desc


def norm_url(u):
    u = u.strip().lower()
    if u.endswith("/"):
        u = u[:-1]
    return u


def parse_aviaryan(text, label):
    """Parse '#### [Name](url)\n\n<img ...>\n\nDesc ...' blocks."""
    entries = []
    blocks = re.split(r"\n#### ", text)
    # section-boundary markers that end a game's description block
    boundaries = ["\n<a name", "\n### ", "\n## ", "\n<details", "\n<!--"]
    for block in blocks[1:]:
        heading, _, body = block.partition("\n")
        m = re.match(r"\[([^\]]+)\]\(([^)]+)\)", heading)
        if not m:
            continue
        name, url = m.group(1).strip(), m.group(2).strip()
        # Truncate body at the first section boundary so headings don't bleed in
        cut = len(body)
        for b in boundaries:
            i = body.find(b)
            if i != -1 and i < cut:
                cut = i
        desc = clean(body[:cut])
        entries.append({
            "name": name,
            "url": url,
            "desc": desc,
            "maker": "",
            "model": "",
            "source": label,
        })
    return entries


def parse_ummydev(text, label):
    """Parse markdown table rows: | [Name](url) | desc | Maker | Model | Play |"""
    entries = []
    row_re = re.compile(
        r"\|\s*\[([^\]]+)\]\(([^)]+)\)\s*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|"
    )
    for m in row_re.finditer(text):
        name, url, desc, maker, model = m.groups()
        entries.append({
            "name": name.strip(),
            "url": url.strip(),
            "desc": clean(desc),
            "maker": maker.strip(),
            "model": model.strip(),
            "source": label,
        })
    return entries


def main():
    seen = {}
    all_entries = []

    for repo, branch, label in SOURCES:
        url = RAW.format(repo=repo, branch=branch)
        try:
            text = fetch(url)
        except Exception as e:
            print(f"WARNING: could not fetch {url}: {e}")
            continue
        if "ummydev" in repo:
            entries = parse_ummydev(text, label)
        else:
            entries = parse_aviaryan(text, label)
        print(f"{label}: parsed {len(entries)} entries")
        for e in entries:
            key = norm_url(e["url"])
            if not key or key in seen:
                continue
            seen[key] = True
            all_entries.append(e)

    for e in STANDALONE_REPOS:
        key = norm_url(e["url"])
        if key in seen:
            continue
        seen[key] = True
        all_entries.append(e)

    print(f"Total unique entries: {len(all_entries)}")

    lines = []
    lines.append("# Awesome HTML Games Built with AI")
    lines.append("")
    lines.append(
        "A curated list of HTML / browser games built with AI. "
        "Originally intended to be scraped from Reddit posts, but Reddit returned "
        "403 (blocked) and `redlib` could not be installed (no API credentials / "
        "SSL certificate issues), so this list was built from GitHub awesome lists "
        "and standalone repositories instead."
    )
    lines.append("")
    lines.append(f"> Total games listed: **{len(all_entries)}**")
    lines.append("")
    lines.append("## Contents")
    lines.append("- [🎮 Games](#-games)")
    lines.append("- [📚 Sources](#-sources)")
    lines.append("")
    lines.append("## 🎮 Games")
    lines.append("")

    by_source = OrderedDict()
    for e in all_entries:
        by_source.setdefault(e["source"], []).append(e)

    for source, ents in by_source.items():
        lines.append(f"### From [{source}]")
        lines.append("")
        lines.append("| Game | Description | Maker | Model | Play |")
        lines.append("|---|---|---|---|---|")
        for e in ents:
            lines.append(
                f"| [{e['name']}]({e['url']}) | {e['desc']} | {e['maker']} | {e['model']} | [Play]({e['url']}) |"
            )
        lines.append("")

    lines.append("## 📚 Sources")
    lines.append("")
    for repo, branch, label in SOURCES:
        lines.append(f"- [{label}](https://github.com/{repo})")
    lines.append("- GitHub search: \"html game built with ai\", \"ai generated html game\"")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append(
        "_Generated automatically. Reddit scraping was blocked (403); `redlib` fallback unavailable. "
        "Data sourced from GitHub awesome lists. Contributions welcome._"
    )
    lines.append("")

    with open("README.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print("README.md written.")


if __name__ == "__main__":
    main()

