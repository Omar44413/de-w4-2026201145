import sqlite3
from datetime import datetime, timezone

import pandas as pd

from src.config import GOLD_DB_PATH, get_logger

logger = get_logger("load")

DDL = """
CREATE TABLE IF NOT EXISTS gold_sensor_daily (
    sensor TEXT NOT NULL,
    day TEXT NOT NULL,
    city TEXT NOT NULL,
    avg_temp_c REAL NOT NULL,
    max_pm25 REAL NOT NULL,
    pm25_gt_35_hours INTEGER NOT NULL,
    updated_at TEXT NOT NULL,
    PRIMARY KEY (sensor, day)
);
"""

UPSERT_SQL = """
INSERT INTO gold_sensor_daily (
    sensor, day, city, avg_temp_c, max_pm25, pm25_gt_35_hours, updated_at
) VALUES (?, ?, ?, ?, ?, ?, ?)
ON CONFLICT(sensor, day) DO UPDATE SET
    city = excluded.city,
    avg_temp_c = excluded.avg_temp_c,
    max_pm25 = excluded.max_pm25,
    pm25_gt_35_hours = excluded.pm25_gt_35_hours,
    updated_at = excluded.updated_at;
"""


def load_gold(gold_df: pd.DataFrame, day: str) -> int:
    GOLD_DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    now_iso = datetime.now(timezone.utc).isoformat()

    with sqlite3.connect(GOLD_DB_PATH) as conn:
        conn.execute(DDL)
        before_count = conn.execute("SELECT COUNT(*) FROM gold_sensor_daily").fetchone()[0]
        records = [
            (
                str(r.sensor),
                str(r.day),
                str(r.city),
                float(r.avg_temp_c),
                float(r.max_pm25),
                int(r.pm25_gt_35_hours),
                now_iso,
            )
            for r in gold_df.itertuples(index=False)
        ]
        conn.executemany(UPSERT_SQL, records)
        conn.commit()
        after_count = conn.execute("SELECT COUNT(*) FROM gold_sensor_daily").fetchone()[0]

    logger.info(
        "LOAD_UPSERT day=%s upserted=%s count_before=%s count_after=%s db=%s",
        day, len(records), before_count, after_count, GOLD_DB_PATH,
    )
    return after_count
