
# CredTech Hackathon — Real-Time Explainable Credit Intelligence (MVP)

End-to-end MVP: ingest structured (Yahoo Finance + World Bank) and unstructured (Google News RSS) data, compute features,
assign an interpretable score (0–100), and serve an **analyst dashboard** via Streamlit.

## Quick Start
```bash
python3 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
# optional: cp .env.example .env  # edit if needed
python -m src.pipelines.run_pipeline
streamlit run src/dashboard/app.py
```
