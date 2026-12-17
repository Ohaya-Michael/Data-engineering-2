SELECT COUNT(*)                         AS trips,
       ROUND(AVG(trip_distance), 2)     AS avg_miles,
       ROUND(SUM(total_amount) / 1e6, 1) AS revenue_m
FROM trips
WHERE trip_distance > 0 AND total_amount > 0;

-- trips by payment type, only types with more than 10,000 trips
SELECT payment_type, COUNT(*) AS n
FROM trips
GROUP BY payment_type
HAVING COUNT(*) > 10000
ORDER BY n DESC;