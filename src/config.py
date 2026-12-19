import logging
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.getenv("PIPELINE_DATA_DIR", BASE_DIR / "data"))
BRONZE_DIR = DATA_DIR / "bronze"
SILVER_DIR = DATA_DIR / "silver"
GOLD_DB_PATH = DATA_DIR / "gold" / "readings.db"
LOG_PATH = Path(os.getenv("PIPELINE_LOG_PATH", BASE_DIR / "logs" / "pipeline.log"))

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000/v1/readings")
REQUEST_TIMEOUT = float(os.getenv("REQUEST_TIMEOUT", "5.0"))
PER_PAGE = int(os.getenv("PER_PAGE", "20"))
MAX_RETRIES = int(os.getenv("MAX_RETRIES", "6"))
BASE_BACKOFF = float(os.getenv("BASE_BACKOFF", "1.0"))
MAX_BACKOFF = float(os.getenv("MAX_BACKOFF", "30.0"))


def get_logger(name: str = "week4_pipeline") -> logging.Logger:
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)
    fmt = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    fh = logging.FileHandler(LOG_PATH, encoding="utf-8")
    fh.setFormatter(fmt)
    sh = logging.StreamHandler()
    sh.setFormatter(fmt)

    logger.addHandler(fh)
    logger.addHandler(sh)
    return logger
