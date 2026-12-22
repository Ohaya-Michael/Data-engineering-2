DROP TABLE IF EXISTS fct_trip;              -- makes the file safe to rerun

CREATE TABLE fct_trip (
  trip_sk          BIGSERIAL PRIMARY KEY,
  pickup_date_key  INT      REFERENCES dim_date,
  pickup_zone_sk   INT      REFERENCES dim_zone,
  dropoff_zone_sk  INT      REFERENCES dim_zone,
  payment_key      SMALLINT REFERENCES dim_payment,
  pickup_at        TIMESTAMP NOT NULL,
  pickup_hour      SMALLINT,
  duration_min     NUMERIC(6,1),
  distance_mi      NUMERIC(7,2),
  fare NUMERIC(8,2), tip NUMERIC(8,2), total NUMERIC(8,2)
);

-- yellow_trips is the raw table loaded in F3 step 4
INSERT INTO fct_trip (pickup_date_key, pickup_zone_sk, dropoff_zone_sk, payment_key,
                      pickup_at, pickup_hour, duration_min, distance_mi, fare, tip, total)
SELECT CAST(to_char(t.tpep_pickup_datetime, 'YYYYMMDD') AS INT),
       pz.zone_sk, dz.zone_sk, t.payment_type,
       t.tpep_pickup_datetime, EXTRACT(hour FROM t.tpep_pickup_datetime),
       EXTRACT(epoch FROM t.tpep_dropoff_datetime - t.tpep_pickup_datetime) / 60,
       t.trip_distance, t.fare_amount, t.tip_amount, t.total_amount
FROM yellow_trips t
JOIN dim_zone pz ON pz.zone_id = t."PULocationID"
     AND t.tpep_pickup_datetime::date BETWEEN pz.valid_from AND pz.valid_to
JOIN dim_zone dz ON dz.zone_id = t."DOLocationID"
     AND t.tpep_pickup_datetime::date BETWEEN dz.valid_from AND dz.valid_to
WHERE t.trip_distance > 0 AND t.trip_distance < 200          -- no 300,000-mile meter glitches
  AND t.total_amount > 0 AND t.total_amount < 5000
  AND t.tpep_dropoff_datetime > t.tpep_pickup_datetime
  AND t.tpep_dropoff_datetime <= t.tpep_pickup_datetime + INTERVAL '3 hours'   -- duration 0–180 min
  AND t.tpep_pickup_datetime >= '2024-01-01' AND t.tpep_pickup_datetime < '2024-02-01';