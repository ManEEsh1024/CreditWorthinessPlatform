
import json, sqlite3, pandas as pd, numpy as np
from ..config import DB_PATH

WEIGHTS = {
    "ret_30d": +1.2,
    "vol_30d": -0.8,
    "drawdown_90d": -1.0,
    "volume_z": -0.3,
    "news_sentiment_7d": +0.8,
    "news_neg_ratio_30d": -1.1,
    "CPI_YOY": -0.2,
    "GDP_GROWTH": +0.3,
}

def _standardize(df: pd.DataFrame) -> pd.DataFrame:
    z = df.copy()
    for col in df.columns:
        mu, sd = df[col].mean(), df[col].std()
        z[col] = 0.0 if sd == 0 or pd.isna(sd) else (df[col] - mu) / sd
    return z

def score_latest():
    conn = sqlite3.connect(DB_PATH)
    feats = pd.read_sql_query("SELECT * FROM features_latest", conn)
    conn.close()
    if feats.empty:
        return 0

    feats["features"] = feats["features_json"].apply(json.loads)
    X = pd.DataFrame(list(feats["features"]))
    Z = _standardize(X)
    contribs = pd.DataFrame({k: Z[k] * WEIGHTS.get(k, 0.0) for k in Z.columns})
    raw = contribs.sum(axis=1)
    score = (1 / (1 + np.exp(-raw))) * 100

    rows = []
    for i, r in feats.iterrows():
        rows.append({
            "ticker": r["ticker"],
            "asof": r["asof"],
            "score": float(score.iloc[i]),
            "contributions_json": contribs.iloc[i].to_json(),
        })
    from ..storage.db import bulk_insert
    bulk_insert("scores", rows)
    return len(rows)
