CREATE TABLE dim_zone (
  zone_sk     SERIAL PRIMARY KEY,           -- surrogate key: one per version
  zone_id     INT NOT NULL,                 -- natural key from TLC
  borough     TEXT, zone TEXT, service_zone TEXT,
  valid_from  DATE NOT NULL,
  valid_to    DATE NOT NULL DEFAULT '9999-12-31',
  is_current  BOOLEAN NOT NULL DEFAULT TRUE
);
CREATE TABLE stg_zone (zone_id INT, borough TEXT, zone TEXT, service_zone TEXT);
-- load raw/taxi_zone_lookup.csv into stg_zone, e.g. with psql:
-- \copy stg_zone FROM '/raw/taxi_zone_lookup.csv' CSV HEADER   (/raw is mounted into the db container)
