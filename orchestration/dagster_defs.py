# orchestration/dagster_defs.py   (uv add dagster dagster-webserver)
import duckdb
from dagster import Definitions, MonthlyPartitionsDefinition, asset

months = MonthlyPartitionsDefinition(start_date="2024-01-01", end_date="2024-07-01")
WH = "warehouse.duckdb"


@asset(partitions_def=months)
def raw_trips(context) -> None:
    m = context.partition_key[:7]
    path = f"raw/yellow_tripdata_{m}.parquet"
    con = duckdb.connect(WH)
    con.execute("DELETE FROM raw.yellow_trips WHERE _source_file = ?", [path])
    con.execute(
        "INSERT INTO raw.yellow_trips SELECT *, filename FROM read_parquet(?, filename = true)",
        [path],
    )


@asset(deps=[raw_trips])
def monthly_summary() -> None:
    duckdb.connect(WH).execute("""CREATE OR REPLACE TABLE main.monthly_summary AS
        SELECT date_trunc('month', tpep_pickup_datetime) AS m, count(*) AS trips
        FROM raw.yellow_trips GROUP BY 1""")


defs = Definitions(assets=[raw_trips, monthly_summary])
