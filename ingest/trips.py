import duckdb

con = duckdb.connect("warehouse.duckdb")
con.sql("CREATE SCHEMA IF NOT EXISTS raw")
con.sql("""CREATE OR REPLACE TABLE raw.yellow_trips AS
           SELECT *, filename AS _source_file FROM read_parquet('raw/yellow_tripdata_2024-*.parquet', filename = true)""")
