#!/usr/bin/env python3
"""
Upwork Job Scraper
Uses Upwork's public RSS feed — no login needed.

Usage:
  python upwork_scraper.py --query "python developer"
  python upwork_scraper.py --query "react frontend" --top 15 --json
"""

import json
import argparse
import xml.etree.ElementTree as ET
from datetime import datetime
from urllib.parse import quote_plus
import requests
import re

RSS_URL = "https://www.upwork.com/ab/feed/jobs/rss"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120"
}


def clean_html(raw: str) -> str:
    return re.sub(r"<[^>]+>", "", raw).strip()


def parse_budget(desc: str) -> str:
    m = re.search(r"(Budget|Hourly Range):\s*([^\n<]+)", desc)
    return m.group(2).strip() if m else "N/A"


def parse_skills(desc: str) -> str:
    m = re.search(r"Skills?:\s*([^\n<]+)", desc)
    return m.group(1).strip() if m else ""


def scrape_upwork(query: str, top: int = 10) -> list[dict]:
    params = {"q": query, "sort": "recency"}
    resp = requests.get(RSS_URL, params=params, headers=HEADERS, timeout=15)
    resp.raise_for_status()

    root = ET.fromstring(resp.content)
    ns = {"dc": "http://purl.org/dc/elements/1.1/"}
    jobs = []

    for item in root.findall(".//item")[:top]:
        title = item.findtext("title", "").strip()
        link = item.findtext("link", "").strip()
        pub_date = item.findtext("pubDate", "").strip()
        desc_raw = item.findtext("description", "")
        desc = clean_html(desc_raw)

        jobs.append({
            "rank": len(jobs) + 1,
            "title": title,
            "url": link,
            "posted": pub_date,
            "budget": parse_budget(desc),
            "skills": parse_skills(desc),
            "snippet": desc[:200] + "..." if len(desc) > 200 else desc,
        })

    return jobs


def print_jobs(jobs: list[dict], query: str):
    print(f"\n💼 Upwork Jobs — \"{query}\" — {datetime.utcnow().strftime('%Y-%m-%d %H:%M')} UTC\n{'─'*60}")
    for j in jobs:
        print(f"  {j['rank']:>2}. {j['title']}")
        print(f"      💰 {j['budget']}")
        if j['skills']:
            print(f"      🔧 {j['skills'][:80]}")
        print(f"      📅 {j['posted']}")
        print(f"      🔗 {j['url']}\n")


def save_json(jobs: list[dict], query: str):
    fname = f"upwork_{query.replace(' ', '_')}_{datetime.utcnow().strftime('%Y%m%d_%H%M')}.json"
    with open(fname, "w") as f:
        json.dump({"query": query, "scraped_at": datetime.utcnow().isoformat(), "jobs": jobs}, f, indent=2)
    print(f"[+] Saved {fname}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--query", required=True, help='Search keyword, e.g. "python developer"')
    p.add_argument("--top", type=int, default=10)
    p.add_argument("--json", action="store_true")
    args = p.parse_args()

    jobs = scrape_upwork(args.query, args.top)
    print_jobs(jobs, args.query)
    if args.json:
        save_json(jobs, args.query)
