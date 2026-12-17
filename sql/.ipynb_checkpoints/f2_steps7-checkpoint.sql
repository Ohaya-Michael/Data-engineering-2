EXPLAIN ANALYZE
SELECT PULocationID, COUNT(*) FROM trips
WHERE tpep_pickup_datetime >= '2024-01-15' GROUP BY 1;