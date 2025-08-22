
import sqlite3, pandas as pd
from ..config import DB_PATH
from ..storage.db import bulk_insert

FEATURES = [
    "ret_30d",
    "vol_30d",
    "drawdown_90d",
    "volume_z",
    "news_sentiment_7d",
    "news_neg_ratio_30d",
    "CPI_YOY",
    "GDP_GROWTH",
]

def compute_features_latest():
    conn = sqlite3.connect(DB_PATH)
    prices = pd.read_sql_query("SELECT * FROM prices", conn, parse_dates=["date"])
    news = pd.read_sql_query("SELECT * FROM news_events", conn, parse_dates=["published"])
    macro = pd.read_sql_query("SELECT * FROM macro", conn, parse_dates=["date"])
    conn.close()

    rows = []
    for ticker, tdf in prices.groupby("ticker"):
        tdf = tdf.sort_values("date").copy()
        tdf["ret"] = tdf["close"].pct_change()
        tdf["ret_30d"] = tdf["close"].pct_change(30)
        tdf["vol_30d"] = tdf["ret"].rolling(30).std()
        rolling_max = tdf["close"].rolling(90).max()
        tdf["drawdown_90d"] = (tdf["close"] / rolling_max) - 1.0
        tdf["volume_z"] = (tdf["volume"] - tdf["volume"].rolling(60).mean()) / (tdf["volume"].rolling(60).std() + 1e-9)

        latest_date = tdf["date"].max()

        ndf = news[news["ticker"] == ticker].copy()
        n7 = ndf[ndf["published"] >= (latest_date - pd.Timedelta(days=7))]
        n30 = ndf[ndf["published"] >= (latest_date - pd.Timedelta(days=30))]
        news_sentiment_7d = n7["sentiment"].mean() if len(n7) else 0.0
        neg_ratio = (n30["tags"].str.contains("negative").sum() / len(n30)) if len(n30) else 0.0

        cpi = macro[macro["series"] == "CPI_YOY"].sort_values("date")["value"].dropna().tail(1).mean()
        gdp = macro[macro["series"] == "GDP_GROWTH"].sort_values("date")["value"].dropna().tail(1).mean()

        last = tdf.iloc[-1]
        feats = {
            "ret_30d": float(last["ret_30d"]) if pd.notna(last["ret_30d"]) else 0.0,
            "vol_30d": float(last["vol_30d"]) if pd.notna(last["vol_30d"]) else 0.0,
            "drawdown_90d": float(last["drawdown_90d"]) if pd.notna(last["drawdown_90d"]) else 0.0,
            "volume_z": float(last["volume_z"]) if pd.notna(last["volume_z"]) else 0.0,
            "news_sentiment_7d": float(news_sentiment_7d),
            "news_neg_ratio_30d": float(neg_ratio),
            "CPI_YOY": float(cpi) if pd.notna(cpi) else 0.0,
            "GDP_GROWTH": float(gdp) if pd.notna(gdp) else 0.0,
        }
        rows.append({
            "ticker": ticker,
            "asof": latest_date.strftime("%Y-%m-%d"),
            "features_json": pd.Series(feats).to_json(),
        })
    bulk_insert("features_latest", rows)
    return len(rows), FEATURES
