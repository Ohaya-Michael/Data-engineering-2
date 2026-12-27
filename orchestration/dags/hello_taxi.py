# orchestration/dags/hello_taxi.py
from datetime import datetime
from airflow.sdk import dag, task


@dag(schedule=None, start_date=datetime(2024, 1, 1), catchup=False, tags=["course"])
def hello_taxi():
    @task
    def count_rows() -> int:
        import duckdb

        return duckdb.execute(
            "select count(*) from '/opt/project/raw/yellow_tripdata_2024-01.parquet'"
        ).fetchone()[0]

    @task
    def report(n: int) -> None:
        print(f"January has {n:,} trips")

    report(count_rows())  # the return value travels as an XCom


hello_taxi()
