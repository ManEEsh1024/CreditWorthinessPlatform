
import streamlit as st
import sqlite3, json, pandas as pd
from ..config import DB_PATH, TICKERS
from ..model.explain import get_latest_explanation
from ..pipelines.run_pipeline import main as run_pipeline

st.set_page_config(page_title="Explainable Credit Intelligence", layout="wide")
st.title("🔎 Explainable Credit Intelligence — MVP")

if st.sidebar.button("🔄 Refresh data now"):
    with st.spinner("Running pipeline (fetch → features → score)..."):
        run_pipeline()
    st.success("Pipeline complete.")

ticker = st.sidebar.selectbox("Issuer (Ticker)", options=TICKERS, index=0)

exp = get_latest_explanation(ticker)
if not exp:
    st.info("No data yet. Click 'Refresh data now'.")
    st.stop()

col1, col2, col3 = st.columns(3)
col1.metric("Ticker", exp["ticker"])
col2.metric("Score", f"{exp['score']:.1f}")
col3.metric("As of", exp["asof"])

st.subheader("Feature Contributions")
contrib = pd.Series(exp["contributions"]).sort_values()
st.bar_chart(contrib)

with st.expander("Current feature values"):
    feat_df = pd.DataFrame([exp["features"]]).T.reset_index()
    feat_df.columns = ["feature", "value"]
    st.dataframe(feat_df, use_container_width=True)

st.subheader("Recent news/events")
conn = sqlite3.connect(DB_PATH)
news = pd.read_sql_query("SELECT * FROM news_events WHERE ticker = ? ORDER BY published DESC LIMIT 25", conn, params=(ticker,))
conn.close()
if news.empty:
    st.info("No news found for this issuer in the lookback window.")
else:
    st.dataframe(news[["published","title","sentiment","tags","link"]], use_container_width=True)

st.subheader("Plain-language summary")
st.write(exp["summary"])

st.caption("MVP: Linear, interpretable scoring using standardized features and fixed weights. Extend with validation, alerts, and agency comparisons.")
