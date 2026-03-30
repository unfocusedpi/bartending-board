"""
data_fetcher.py
Pulls articles from NewsAPI and RSS feeds for each of the four sections.
Returns a list of article dicts: {title, summary, source, date, url}
"""

import logging
import re
from datetime import datetime, timedelta, timezone

import feedparser
import requests

from config import NEWSAPI_QUERIES, NEWS_API_BASE, RSS_FEEDS, RSS_KEYWORDS

logger = logging.getLogger(__name__)


def _clean_text(text: str) -> str:
    """Strip HTML tags and collapse whitespace."""
    text = re.sub(r"<[^>]+>", "", text or "")
    return " ".join(text.split()).strip()


def _parse_date(date_str: str) -> str:
    """Return a human-readable short date like 'Feb 20' or empty string."""
    if not date_str:
        return ""
    for fmt in ("%a, %d %b %Y %H:%M:%S %z", "%Y-%m-%dT%H:%M:%SZ",
                "%Y-%m-%dT%H:%M:%S%z"):
        try:
            dt = datetime.strptime(date_str[:30], fmt)
            return dt.strftime("%b %d")
        except ValueError:
            continue
    return date_str[:10]


# ---------------------------------------------------------------------------
# NewsAPI
# ---------------------------------------------------------------------------

def fetch_newsapi_section(section_key: str, api_key: str) -> list[dict]:
    """
    Runs all queries for a section and returns deduplicated articles.
    Each article: {title, summary, source, date, url}
    """
    yesterday = (datetime.now(timezone.utc) - timedelta(days=30)).strftime("%Y-%m-%d")
    seen_titles: set[str] = set()
    articles: list[dict] = []

    queries = NEWSAPI_QUERIES.get(section_key, [])
    for query in queries:
        params = {
            "q": query,
            "language": "en",
            "from": yesterday,
            "sortBy": "publishedAt",
            "pageSize": 10,
            "apiKey": api_key,
        }
        try:
            resp = requests.get(NEWS_API_BASE, params=params, timeout=10)
            resp.raise_for_status()
            data = resp.json()
        except Exception as e:
            logger.warning("NewsAPI request failed for section %s: %s", section_key, e)
            continue

        for item in data.get("articles", []):
            title = _clean_text(item.get("title") or "")
            if not title or title in seen_titles or "[Removed]" in title:
                continue
            seen_titles.add(title)
            articles.append({
                "title": title,
                "summary": _clean_text(item.get("description") or ""),
                "source": item.get("source", {}).get("name", ""),
                "date": _parse_date(item.get("publishedAt", "")),
                "url": item.get("url", ""),
            })

    return articles


# ---------------------------------------------------------------------------
# RSS feeds
# ---------------------------------------------------------------------------

def _is_relevant(entry: dict, keywords: list[str]) -> bool:
    text = (
        (entry.get("title") or "") + " " + (entry.get("summary") or "")
    ).lower()
    return any(kw.lower() in text for kw in keywords)


def fetch_rss_section(section_key: str) -> list[dict]:
    """
    Parses all RSS feeds for a section, filters by keywords, returns articles.
    """
    feeds = RSS_FEEDS.get(section_key, [])
    keywords = RSS_KEYWORDS.get(section_key, [])
    seen_titles: set[str] = set()
    articles: list[dict] = []

    for feed_url in feeds:
        try:
            feed = feedparser.parse(feed_url)
        except Exception as e:
            logger.warning("RSS fetch failed for %s: %s", feed_url, e)
            continue

        feed_name = feed.feed.get("title", feed_url)

        for entry in feed.entries[:20]:
            title = _clean_text(entry.get("title") or "")
            if not title or title in seen_titles:
                continue
            if not _is_relevant({"title": title, "summary": entry.get("summary", "")}, keywords):
                continue
            seen_titles.add(title)

            # Parse published date
            pub = entry.get("published", "") or entry.get("updated", "")
            articles.append({
                "title": title,
                "summary": _clean_text(entry.get("summary") or ""),
                "source": feed_name,
                "date": _parse_date(pub),
                "url": entry.get("link", ""),
            })

    return articles


# ---------------------------------------------------------------------------
# Combined fetch
# ---------------------------------------------------------------------------

def fetch_all_articles(section_key: str, news_api_key: str | None) -> list[dict]:
    """
    Returns combined and deduplicated articles from NewsAPI + RSS for a section.
    NewsAPI results come first (more targeted); RSS fills in additional items.
    """
    articles: list[dict] = []
    seen_titles: set[str] = set()

    if news_api_key:
        for art in fetch_newsapi_section(section_key, news_api_key):
            if art["title"] not in seen_titles:
                seen_titles.add(art["title"])
                articles.append(art)
    else:
        logger.warning("No NEWS_API_KEY — falling back to RSS only for %s", section_key)

    for art in fetch_rss_section(section_key):
        if art["title"] not in seen_titles:
            seen_titles.add(art["title"])
            articles.append(art)

    return articles
