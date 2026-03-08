#!/usr/bin/env python3
"""
Hacker News Top 10 Scraper
Saves to JSON and optionally sends to Telegram.

Usage:
  python hn_scraper.py              # save to hn_top10.json
  python hn_scraper.py --telegram   # also send to Telegram
"""

import json
import sys
import os
import requests
from datetime import datetime

HN_API = "https://hacker-news.firebaseio.com/v0"
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")


def fetch_top_stories(n=10) -> list[dict]:
    ids = requests.get(f"{HN_API}/topstories.json").json()[:n]
    stories = []
    for sid in ids:
        item = requests.get(f"{HN_API}/item/{sid}.json").json()
        stories.append({
            "rank": len(stories) + 1,
            "title": item.get("title"),
            "url": item.get("url", f"https://news.ycombinator.com/item?id={sid}"),
            "score": item.get("score"),
            "comments": item.get("descendants", 0),
            "by": item.get("by"),
            "hn_link": f"https://news.ycombinator.com/item?id={sid}",
        })
    return stories


def save_json(stories: list[dict], path="hn_top10.json"):
    data = {"scraped_at": datetime.utcnow().isoformat(), "stories": stories}
    with open(path, "w") as f:
        json.dump(data, f, indent=2)
    print(f"[+] Saved to {path}")


def send_telegram(stories: list[dict]):
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        print("[!] Set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID env vars")
        return
    lines = [f"🔥 *HN Top 10* — {datetime.utcnow().strftime('%Y-%m-%d %H:%M')} UTC\n"]
    for s in stories:
        lines.append(
            f"*{s['rank']}.* [{s['title']}]({s['url']})\n"
            f"   ⬆ {s['score']} pts | 💬 {s['comments']} | 👤 {s['by']}"
        )
    text = "\n\n".join(lines)
    r = requests.post(
        f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage",
        json={"chat_id": TELEGRAM_CHAT_ID, "text": text, "parse_mode": "Markdown", "disable_web_page_preview": True},
    )
    print(f"[+] Telegram: {r.status_code}")


if __name__ == "__main__":
    stories = fetch_top_stories(10)
    save_json(stories)
    if "--telegram" in sys.argv:
        send_telegram(stories)
