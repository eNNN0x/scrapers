# 🕷️ Web Scrapers Collection

Three lightweight, zero-auth Python scrapers for daily use.

| Scraper | Source | Output |
|---|---|---|
| `hn_scraper.py` | Hacker News | JSON + Telegram |
| `github_trending.py` | GitHub Trending | CLI summary + JSON |
| `upwork_scraper.py` | Upwork RSS | CLI listings + JSON |

---

## Setup

```bash
pip install -r requirements.txt
```

---

## Usage

### 1. Hacker News Top 10
```bash
# Save to hn_top10.json
python hn/hn_scraper.py

# Send to Telegram too
TELEGRAM_BOT_TOKEN=xxx TELEGRAM_CHAT_ID=yyy python hn/hn_scraper.py --telegram
```

### 2. GitHub Trending
```bash
# All languages
python github_trending/github_trending.py

# Python repos, save JSON
python github_trending/github_trending.py --lang python --json

# Rust, weekly, top 5
python github_trending/github_trending.py --lang rust --since weekly --top 5
```

### 3. Upwork Jobs
```bash
python upwork/upwork_scraper.py --query "python developer"
python upwork/upwork_scraper.py --query "react frontend" --top 15 --json
```

---

## Telegram Setup (for HN scraper)

1. Message `@BotFather` on Telegram → `/newbot` → get token
2. Message `@userinfobot` → get your chat ID
3. Export env vars or put them in a `.env` file

---

## Automate with cron

```bash
# Run HN scraper every morning at 8am
0 8 * * * cd /path/to/scrapers && python hn/hn_scraper.py --telegram

# GitHub trending every day at 9am
0 9 * * * cd /path/to/scrapers && python github_trending/github_trending.py --lang python --json
```

---

## Structure

```
scrapers/
├── hn/
│   └── hn_scraper.py
├── github_trending/
│   └── github_trending.py
├── upwork/
│   └── upwork_scraper.py
├── requirements.txt
└── README.md
```
