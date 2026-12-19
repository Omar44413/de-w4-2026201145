import json
from pathlib import Path

import pandas as pd

from src.config import BRONZE_DIR, SILVER_DIR, get_logger

logger = get_logger("transform")


def bronze_to_silver(day: str) -> Path:
    day_bronze = BRONZE_DIR / day
    page_files = sorted(day_bronze.glob("page_*.json"), key=lambda p: int(p.stem.split("_")[1]))
    if not page_files:
        raise FileNotFoundError(f"No bronze files found in {day_bronze}")

    rows: list[dict] = []
    for pf in page_files:
        payload = json.loads(pf.read_text(encoding="utf-8"))
        rows.extend(payload.get("items", []))

    df = pd.DataFrame(rows)
    df["sensor"] = df["sensor"].astype("string")
    df["city"] = df["city"].astype("string")
    df["ts"] = pd.to_datetime(df["ts"], format="ISO8601")
    df["day"] = df["ts"].dt.strftime("%Y-%m-%d").astype("string")
    df["temp_c"] = pd.to_numeric(df["temp_c"], errors="raise").astype("float64")
    df["pm25"] = pd.to_numeric(df["pm25"], errors="raise").astype("float64")

    df = df.drop_duplicates(subset=["sensor", "ts"]).sort_values(["sensor", "ts"])

    out_dir = SILVER_DIR / f"day={day}"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "readings.parquet"
    df.to_parquet(out_path, index=False)

    logger.info("SILVER_WRITTEN day=%s rows=%s path=%s", day, len(df), out_path)
    return out_path


def silver_to_gold_df(day: str) -> pd.DataFrame:
    silver_path = SILVER_DIR / f"day={day}" / "readings.parquet"
    df = pd.read_parquet(silver_path)
    df["is_pm25_gt_35"] = (df["pm25"] > 35.0).astype("int64")

    gold = df.groupby(["sensor", "day", "city"], as_index=False).agg(
        avg_temp_c=("temp_c", "mean"),
        max_pm25=("pm25", "max"),
        pm25_gt_35_hours=("is_pm25_gt_35", "sum"),
    )
    gold["avg_temp_c"] = gold["avg_temp_c"].round(2)
    gold["max_pm25"] = gold["max_pm25"].round(1)
    gold["pm25_gt_35_hours"] = gold["pm25_gt_35_hours"].astype("int64")

    logger.info("GOLD_TRANSFORMED day=%s groups=%s", day, len(gold))
    return gold


def transform_day(day: str) -> pd.DataFrame:
    bronze_to_silver(day)
    return silver_to_gold_df(day)
