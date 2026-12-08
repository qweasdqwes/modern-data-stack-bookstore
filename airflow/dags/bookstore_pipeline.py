from datetime import timedelta
import os
from pathlib import Path
import subprocess

import pendulum
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator

ROOT = Path(os.environ.get("BOOKSTORE_DIR", "/opt/bookstore"))
BIN = Path(os.environ.get("BOOKSTORE_BIN", "/opt/bookstore-venv/bin"))
PROJECT = ROOT / "bookstore_dbt"

def extract_load():
    subprocess.run([BIN / "python", ROOT / "data_generator.py"], check=True)

with DAG(
    "bookstore_elt_pipeline", start_date=pendulum.datetime(2026, 1, 1, tz="UTC"),
    schedule="@daily", catchup=False, max_active_runs=1,
    default_args={"owner": "bookstore", "retries": 1, "retry_delay": timedelta(minutes=5)},
    tags=["bookstore"],
) as dag:
    extract_load_task = PythonOperator(task_id="extract_and_load", python_callable=extract_load)
    dbt_run_task = BashOperator(task_id="dbt_run", bash_command=f'"{BIN}/dbt" run --project-dir "{PROJECT}" --profiles-dir "{PROJECT}"')
    dbt_test_task = BashOperator(task_id="dbt_test", bash_command=f'"{BIN}/dbt" test --project-dir "{PROJECT}" --profiles-dir "{PROJECT}"')
    extract_load_task >> dbt_run_task >> dbt_test_task
