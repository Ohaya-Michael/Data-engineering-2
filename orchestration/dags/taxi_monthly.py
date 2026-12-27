# orchestration/dags/taxi_monthly.py
from datetime import datetime, timedelta
from airflow.sdk import dag, task

P = "/opt/project"


def notify(context):
    ti = context["task_instance"]
    print(
        f"ALERT {ti.dag_id}.{ti.task_id} failed for {context['ds']}"
    )  # swap for Slack/email


@dag(
    schedule="@monthly",
    start_date=datetime(2024, 1, 1),
    end_date=datetime(2024, 6, 30),
    catchup=True,
    max_active_runs=1,
    tags=["course"],
    default_args={
        "retries": 2,
        "retry_delay": timedelta(minutes=2),
        "on_failure_callback": notify,
    },
)
def taxi_monthly():
    @task
    def extract(ds=None) -> str:
        import os
        import shutil
        import urllib.request

        month = ds[:7]
        path = f"raw/yellow_tripdata_{month}.parquet"  # relative, the same form DE4 stored in _source_file
        if os.path.exists(
            f"{P}/{path}"
        ):  # already downloaded (F1/DE4): nothing to fetch
            return path
        req = urllib.request.Request(
            f"https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_{month}.parquet",
            headers={"User-Agent": "Mozilla/5.0"},
        )  # the server can refuse Python's default agent (HTTP 403)
        with (
            urllib.request.urlopen(req, timeout=300) as r,
            open(f"{P}/{path}", "wb") as f,
        ):
            shutil.copyfileobj(r, f)
        return path

    @task
    def load(path: str, ds=None) -> None:
        import duckdb

        full = f"{P}/{path}"
        con = duckdb.connect(f"{P}/warehouse.duckdb")
        con.execute("CREATE SCHEMA IF NOT EXISTS raw")
        con.execute(
            """CREATE TABLE IF NOT EXISTS raw.yellow_trips AS
                       SELECT *, ?::VARCHAR AS _source_file FROM read_parquet(?, filename = true) LIMIT 0""",
            [path, full],
        )
        con.execute(
            "DELETE FROM raw.yellow_trips WHERE _source_file = ?", [path]
        )  # idempotent
        con.execute(
            "INSERT INTO raw.yellow_trips SELECT *, ?::VARCHAR FROM read_parquet(?, filename = true)",
            [path, full],
        )

    @task.bash
    def dbt_build() -> str:
        # --no-partial-parse: target/ is shared with your machine, where dbt cached /home/... paths
        return f"cd {P}/transform && dbt deps && dbt build --profiles-dir . --no-partial-parse"

    load(extract()) >> dbt_build()


taxi_monthly()
