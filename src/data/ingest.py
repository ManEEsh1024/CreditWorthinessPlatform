import os, requests
from datetime import datetime, timedelta
from ..config import TICKERS, REFRESH_LOOKBACK_DAYS, ALPHAVANTAGE_API_KEY
from ..storage.db import bulk_insert

API_KEY = ALPHAVANTAGE_API_KEY
BASE_URL = "https://www.alphavantage.co/query"

def _fetch_prices_for_ticker(ticker: str):
    """Fetch daily prices for one ticker from Alpha Vantage (free endpoint)."""
    params = {
        "function": "TIME_SERIES_DAILY",
        "symbol": ticker,
        "outputsize": "compact",  # last 100 days
        "apikey": API_KEY,
    }

    resp = requests.get(BASE_URL, params=params)
    resp.raise_for_status()
    data = resp.json()

    if "Time Series (Daily)" not in data:
        print(f"Alpha Vantage error for {ticker}: {data}")
        return []

    ts = data["Time Series (Daily)"]

    cutoff = datetime.utcnow() - timedelta(days=REFRESH_LOOKBACK_DAYS)
    rows = []
    for date, values in ts.items():
        dt = datetime.strptime(date, "%Y-%m-%d")
        if dt < cutoff:
            continue
        rows.append({
            "ticker": ticker,
            "date": date,
            "close": float(values["4. close"]),
            "volume": float(values.get("5. volume", 0)),  # ✅ correct key
        })
    return rows

def fetch_prices():
    """Fetch prices for all tickers in config.TICKERS and insert into DB."""
    total = 0
    for t in TICKERS:
        try:
            rows = _fetch_prices_for_ticker(t)
            bulk_insert("prices", rows)
            print(f"{t}: inserted {len(rows)} price rows")
            total += len(rows)
        except Exception as e:
            print(f"Failed to fetch {t}: {e}")
    return total
