import sys
from datetime import datetime, timedelta
from pathlib import Path

from airflow import DAG
from airflow.operators.python import PythonOperator

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.extract import extract_day
from src.load import load_gold
from src.transform import silver_to_gold_df, transform_day


def task_extract(ds: str) -> None:
    extract_day(ds)


def task_transform(ds: str) -> None:
    transform_day(ds)


def task_load(ds: str) -> None:
    gold_df = silver_to_gold_df(ds)
    load_gold(gold_df, ds)


default_args = {
    "owner": "2026201145",
    "retries": 2,
    "retry_delay": timedelta(seconds=10),
}

with DAG(
    dag_id="week4_2026201145",
    default_args=default_args,
    description="Week 4 idempotent pipeline for unreliable readings API",
    start_date=datetime(2026, 11, 1),
    end_date=datetime(2026, 11, 7),
    schedule="@daily",
    catchup=True,
    max_active_runs=1,
    tags=["week4", "2026201145"],
) as dag:
    extract = PythonOperator(
        task_id="extract",
        python_callable=task_extract,
        op_kwargs={"ds": "{{ ds }}"},
    )
    transform = PythonOperator(
        task_id="transform",
        python_callable=task_transform,
        op_kwargs={"ds": "{{ ds }}"},
    )
    load = PythonOperator(
        task_id="load",
        python_callable=task_load,
        op_kwargs={"ds": "{{ ds }}"},
    )

    extract >> transform >> load
