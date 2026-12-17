-- 1. ranking within groups: top 3 drop-off zones per pickup borough
WITH od AS (
  SELECT pu.Borough, dz.Zone AS dropoff_zone, COUNT(*) AS trips
  FROM trips t
  JOIN zones pu ON t.PULocationID = pu.LocationID
  JOIN zones dz ON t.DOLocationID = dz.LocationID
  GROUP BY ALL
)
SELECT * FROM od
QUALIFY ROW_NUMBER() OVER (PARTITION BY Borough ORDER BY trips DESC) <= 3
ORDER BY Borough, trips DESC;

-- 2. compare with the previous row, 3. moving average, 4. running total
WITH daily AS (
  SELECT CAST(tpep_pickup_datetime AS DATE) AS d, COUNT(*) AS trips
  FROM trips GROUP BY 1
)
SELECT d, trips,
       trips - LAG(trips) OVER (ORDER BY d)                                        AS vs_yesterday,
       ROUND(AVG(trips) OVER (ORDER BY d ROWS BETWEEN 6 PRECEDING AND CURRENT ROW)) AS ma7,
       SUM(trips) OVER (ORDER BY d ROWS UNBOUNDED PRECEDING)                       AS running
FROM daily
ORDER BY d;