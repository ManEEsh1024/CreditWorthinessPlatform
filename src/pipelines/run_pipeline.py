
import os, csv, time
from ..storage.db import init_db
from ..data.ingest import fetch_prices
from ..data.macro import fetch_world_bank_series
from ..data.news import fetch_news_for_ticker
from ..data.features import compute_features_latest
from ..model.scoring import score_latest
from ..config import TICKERS

def _issuer_map():
    path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "..", "data", "issuers.csv")
    m = {}
    with open(path, "r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            m[row["ticker"]] = row["name"]
    return m

def main():
    print("Initializing DB...")
    init_db()

    print("Fetching prices...")
    n_prices = fetch_prices()
    print(f"Inserted/updated {n_prices} price rows")

    print("Fetching macro...")
    n_macro = fetch_world_bank_series()
    print(f"Inserted/updated {n_macro} macro rows")

    print("Fetching news...")
    imap = _issuer_map()
    total_news = 0
    for t in TICKERS:
        total_news += fetch_news_for_ticker(t, imap.get(t, t))
        time.sleep(0.5)
    print(f"Inserted/updated {total_news} news rows")

    print("Computing features...")
    n_feat, cols = compute_features_latest()
    print(f"Computed {n_feat} feature rows with columns: {cols}")

    print("Scoring...")
    n_scores = score_latest()
    print(f"Scored {n_scores} tickers")

if __name__ == "__main__":
    main()
