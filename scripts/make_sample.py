# scripts/make_sample.py: a small synthetic warehouse, so CI needs no downloads
import duckdb

con = duckdb.connect("warehouse.duckdb")
con.execute("CREATE SCHEMA IF NOT EXISTS raw")
con.execute("""
CREATE OR REPLACE TABLE raw.yellow_trips AS
SELECT (i % 2 + 1)::BIGINT                                      AS VendorID,
       TIMESTAMP '2024-01-01' + INTERVAL (i * 7) MINUTE          AS tpep_pickup_datetime,
       TIMESTAMP '2024-01-01' + INTERVAL (i * 7 + 12) MINUTE     AS tpep_dropoff_datetime,
       (i % 3 + 1)::DOUBLE                                      AS passenger_count,
       (2.5 + (i % 10))::DOUBLE                                 AS trip_distance,
       (i % 263 + 1)::INTEGER                                   AS PULocationID,
       ((i * 7) % 263 + 1)::INTEGER                             AS DOLocationID,
       (i % 2 + 1)::BIGINT                                      AS payment_type,
       (12.0 + (i % 20))::DOUBLE                                AS fare_amount,
       2.0::DOUBLE                                              AS tip_amount,
       (18.0 + (i % 20))::DOUBLE                                AS total_amount,
       'sample'                                                 AS _source_file
FROM range(40 * 24 * 60 // 7) t(i)""")
con.execute("""
CREATE OR REPLACE TABLE raw.weather_hourly AS
SELECT strftime(TIMESTAMP '2024-01-01' + INTERVAL (i) HOUR, '%Y-%m-%dT%H:%M') AS time,
       (5.0 + (i % 10))::DOUBLE                        AS temp_c,
       CASE WHEN i % 9 = 0 THEN 2.0 ELSE 0.0 END::DOUBLE AS precip_mm
FROM range(40 * 24) t(i)""")
for t in ["raw.yellow_trips", "raw.weather_hourly"]:
    print(t, con.execute(f"SELECT count(*) FROM {t}").fetchone()[0])
