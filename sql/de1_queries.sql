
-- weekend vs weekday revenue per borough
SELECT z.borough, d.is_weekend, ROUND(SUM(f.total) / COUNT(DISTINCT d.full_date)) AS revenue_per_day
FROM fct_trip f
JOIN dim_date d ON d.date_key = f.pickup_date_key
JOIN dim_zone z ON z.zone_sk = f.pickup_zone_sk
GROUP BY 1, 2 ORDER BY 1, 2;

-- payment mix by hour
SELECT f.pickup_hour, p.description, COUNT(*) AS trips
FROM fct_trip f JOIN dim_payment p USING (payment_key)
GROUP BY 1, 2 ORDER BY 1, 3 DESC;