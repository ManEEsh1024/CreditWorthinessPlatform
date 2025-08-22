
import json, sqlite3, pandas as pd
from typing import Dict
from ..config import DB_PATH

def get_latest_explanation(ticker: str) -> Dict:
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM scores WHERE ticker = ? ORDER BY asof DESC LIMIT 1", conn, params=(ticker,))
    feats = pd.read_sql_query("SELECT * FROM features_latest WHERE ticker = ?", conn, params=(ticker,))
    conn.close()
    if df.empty or feats.empty:
        return {}

    contrib = json.loads(df.iloc[0]["contributions_json"])
    feats_d = json.loads(feats.iloc[0]["features_json"])
    asof = df.iloc[0]["asof"]
    score = float(df.iloc[0]["score"])

    s = pd.Series(contrib).sort_values(ascending=False)
    top_pos = s.head(3).to_dict()
    top_neg = s.tail(3).to_dict()

    summary = (
        f"As of {asof}, the credit score is {score:.1f}. "
        f"Top positive drivers: {', '.join([f'{k}({v:+.2f})' for k,v in top_pos.items()])}. "
        f"Top negative drivers: {', '.join([f'{k}({v:+.2f})' for k,v in top_neg.items()])}. "
        "Contributions are computed from standardized features and fixed weights."
    )

    return {
        "ticker": ticker,
        "asof": asof,
        "score": score,
        "features": feats_d,
        "contributions": contrib,
        "top_positive": top_pos,
        "top_negative": top_neg,
        "summary": summary,
    }
