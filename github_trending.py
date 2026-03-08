#!/usr/bin/env python3
"""
GitHub Trending Scraper
Scrapes trending repos by language and outputs a daily summary.

Usage:
  python github_trending.py                    # all languages
  python github_trending.py --lang python      # Python only
  python github_trending.py --lang rust --top 5
"""

import json
import sys
import argparse
import requests
from bs4 import BeautifulSoup
from datetime import datetime

BASE_URL = "https://github.com/trending"
HEADERS = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"}


def scrape_trending(lang: str = "", since: str = "daily", top: int = 10) -> list[dict]:
    url = f"{BASE_URL}/{lang}?since={since}"
    resp = requests.get(url, headers=HEADERS, timeout=10)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    repos = []
    for article in soup.select("article.Box-row")[:top]:
        name_tag = article.select_one("h2 a")
        full_name = name_tag["href"].lstrip("/") if name_tag else "N/A"
        desc_tag = article.select_one("p")
        desc = desc_tag.get_text(strip=True) if desc_tag else ""
        stars_tag = article.select_one("a[href$='/stargazers']")
        stars = stars_tag.get_text(strip=True) if stars_tag else "0"
        lang_tag = article.select_one("[itemprop='programmingLanguage']")
        language = lang_tag.get_text(strip=True) if lang_tag else lang or "N/A"
        today_tag = article.select("span.d-inline-block.float-sm-right")
        today_stars = today_tag[-1].get_text(strip=True) if today_tag else "N/A"

        repos.append({
            "rank": len(repos) + 1,
            "full_name": full_name,
            "url": f"https://github.com/{full_name}",
            "description": desc,
            "language": language,
            "stars": stars,
            "stars_today": today_stars,
        })
    return repos


def print_summary(repos: list[dict], lang: str):
    lang_label = lang.capitalize() if lang else "All Languages"
    print(f"\n📈 GitHub Trending — {lang_label} — {datetime.utcnow().strftime('%Y-%m-%d')}\n{'─'*60}")
    for r in repos:
        print(f"  {r['rank']:>2}. {r['full_name']}")
        print(f"      {r['description'][:80]}" if r['description'] else "")
        print(f"      ⭐ {r['stars']}  +{r['stars_today']}  [{r['language']}]")
    print()


def save_json(repos: list[dict], lang: str):
    fname = f"trending_{lang or 'all'}_{datetime.utcnow().strftime('%Y%m%d')}.json"
    with open(fname, "w") as f:
        json.dump({"scraped_at": datetime.utcnow().isoformat(), "repos": repos}, f, indent=2)
    print(f"[+] Saved {fname}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--lang", default="", help="Language filter, e.g. python, rust, typescript")
    p.add_argument("--since", default="daily", choices=["daily", "weekly", "monthly"])
    p.add_argument("--top", type=int, default=10)
    p.add_argument("--json", action="store_true")
    args = p.parse_args()

    repos = scrape_trending(args.lang, args.since, args.top)
    print_summary(repos, args.lang)
    if args.json:
        save_json(repos, args.lang)
