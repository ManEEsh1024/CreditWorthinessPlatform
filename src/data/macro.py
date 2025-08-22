
import requests
from ..config import WORLD_BANK_COUNTRY
from ..storage.db import bulk_insert

BASE = "https://api.worldbank.org/v2/country/{country}/indicator/{series}?format=json&per_page=200"

SERIES = {
    "CPI_YOY": "FP.CPI.TOTL.ZG",
    "GDP_GROWTH": "NY.GDP.MKTP.KD.ZG",
}

def fetch_world_bank_series():
    rows = []
    for label, series in SERIES.items():
        url = BASE.format(country=WORLD_BANK_COUNTRY, series=series)
        r = requests.get(url, timeout=20)
        r.raise_for_status()
        data = r.json()
        if not isinstance(data, list) or len(data) < 2:
            continue
        for entry in data[1]:
            year = entry.get("date")
            val = entry.get("value")
            if val is None:
                continue
            rows.append({
                "series": label,
                "date": f"{year}-12-31",
                "value": float(val),
            })
    bulk_insert("macro", rows)
    return len(rows)
