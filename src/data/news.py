import urllib.parse
import feedparser, yaml, os
from datetime import datetime, timedelta
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from ..config import NEWS_LOOKBACK_DAYS
from ..storage.db import bulk_insert


analyzer = SentimentIntensityAnalyzer()

def _load_keywords():
    path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "..", "data", "seed", "news_keywords.yaml")
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

KEYWORDS = _load_keywords()

def _tag_headline(headline_lower: str):
    tags = []
    for tag in ("positive","negative","neutral"):
        for kw in KEYWORDS.get(tag, []):
            if kw in headline_lower:
                tags.append(tag)
                break
    return list(set(tags)) or ["neutral"]

def _rss_url(query: str, days: int):
    encoded_query = urllib.parse.quote(query)
    return f"https://news.google.com/rss/search?q={encoded_query}+when:{days}d&hl=en-US&gl=US&ceid=US:en"

def fetch_news_for_ticker(ticker: str, company_name: str):
    url = _rss_url(f"{company_name} OR {ticker}", NEWS_LOOKBACK_DAYS)
    feed = feedparser.parse(url)
    rows = []
    cutoff = datetime.utcnow() - timedelta(days=NEWS_LOOKBACK_DAYS)
    for e in feed.entries:
        title = e.get("title", "")
        link = e.get("link", "")
        published = e.get("published_parsed") or e.get("updated_parsed")
        if not published:
            continue
        pub_dt = datetime(*published[:6])
        if pub_dt < cutoff:
            continue
        comp = analyzer.polarity_scores(title)["compound"]
        tags = _tag_headline(title.lower())
        rows.append({
            "ticker": ticker,
            "published": pub_dt.strftime("%Y-%m-%d %H:%M:%S"),
            "title": title,
            "link": link,
            "sentiment": float(comp),
            "tags": ",".join(tags),
        })
    bulk_insert("news_events", rows)
    return len(rows)
