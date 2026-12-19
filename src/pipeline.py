import argparse
import re
import sqlite3
from datetime import date, timedelta

from src.config import GOLD_DB_PATH, LOG_PATH, get_logger
from src.extract import extract_day
from src.load import load_gold
from src.transform import transform_day

logger = get_logger("pipeline")


def run_day(day: str) -> None:
    logger.info("PIPELINE_START day=%s", day)
    extract_day(day)
    gold_df = transform_day(day)
    load_gold(gold_df, day)
    logger.info("PIPELINE_END day=%s", day)


def summarize_for_report() -> None:
    text = LOG_PATH.read_text(encoding="utf-8")
    total_requests = len(re.findall(r"REQUEST_SENT", text))
    count_429 = len(re.findall(r"HTTP_429", text))
    count_503 = len(re.findall(r"HTTP_503", text))
    retries = len(re.findall(r"RETRY_SLEEP", text))
    waits = [float(x) for x in re.findall(r"sleep_sec=([0-9.]+)", text)]
    max_wait = max(waits) if waits else 0.0

    print("=== LOG METRICS ===")
    print(f"Total requests : {total_requests}")
    print(f"HTTP 429       : {count_429}")
    print(f"HTTP 503       : {count_503}")
    print(f"Total retries  : {retries}")
    print(f"Max wait (sec) : {max_wait:.3f}")

    if GOLD_DB_PATH.exists():
        with sqlite3.connect(GOLD_DB_PATH) as conn:
            total_rows = conn.execute("SELECT COUNT(*) FROM gold_sensor_daily").fetchone()[0]
            top = conn.execute(
                """
                SELECT sensor, day, city, pm25_gt_35_hours, max_pm25, avg_temp_c
                FROM gold_sensor_daily
                ORDER BY pm25_gt_35_hours DESC, max_pm25 DESC
                LIMIT 5
                """
            ).fetchall()
        print("\n=== GOLD METRICS ===")
        print(f"Gold COUNT(*)  : {total_rows}")
        print("Top PM2.5 > 35 (sensor, day, city, hours, max_pm25, avg_temp_c):")
        for row in top:
            print(" ", row)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", help="Single date YYYY-MM-DD")
    parser.add_argument("--start-date", help="Range start YYYY-MM-DD")
    parser.add_argument("--end-date", help="Range end YYYY-MM-DD")
    parser.add_argument("--summary", action="store_true", help="Print report stats")
    args = parser.parse_args()

    if args.date:
        run_day(args.date)
    elif args.start_date and args.end_date:
        cur = date.fromisoformat(args.start_date)
        end = date.fromisoformat(args.end_date)
        while cur <= end:
            run_day(cur.isoformat())
            cur += timedelta(days=1)

    if args.summary:
        summarize_for_report()


if __name__ == "__main__":
    main()
