import os
from dotenv import load_dotenv

load_dotenv()

TICKERS = [t.strip() for t in os.getenv("TICKERS", "AAPL,MSFT,TSLA").split(",") if t.strip()]
WORLD_BANK_COUNTRY = os.getenv("WORLD_BANK_COUNTRY", "USA")
REFRESH_LOOKBACK_DAYS = int(os.getenv("REFRESH_LOOKBACK_DAYS", "365"))
NEWS_LOOKBACK_DAYS = int(os.getenv("NEWS_LOOKBACK_DAYS", "30"))

ALPHAVANTAGE_API_KEY = os.getenv("ALPHAVANTAGE_API_KEY")   # 🔑 add this line

CACHE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".cache")
os.makedirs(CACHE_DIR, exist_ok=True)

DB_PATH = os.path.join(CACHE_DIR, "creditx.db")
ARTIFACTS_DIR = CACHE_DIR
