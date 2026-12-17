
CREATE OR REPLACE VIEW trips AS
  SELECT * FROM read_parquet('raw/yellow_tripdata_2024-*.parquet');
CREATE OR REPLACE VIEW zones AS
  SELECT * FROM read_csv_auto('raw/taxi_zone_lookup.csv');
DESCRIBE trips;