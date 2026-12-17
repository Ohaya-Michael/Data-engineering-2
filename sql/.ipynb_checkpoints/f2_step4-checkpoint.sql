WITH banded AS (
  SELECT *,
         CASE WHEN trip_distance < 1  THEN '0-1 mi'
              WHEN trip_distance < 3  THEN '1-3 mi'
              WHEN trip_distance < 10 THEN '3-10 mi'
              ELSE '10+ mi' END AS band
  FROM trips WHERE trip_distance > 0 AND fare_amount > 0
), tipped AS (
  SELECT band, tip_amount / fare_amount AS tip_rate
  FROM banded WHERE payment_type = 1          -- tips are only recorded for card
)
SELECT band, COUNT(*) AS trips, ROUND(MEDIAN(tip_rate), 3) AS median_tip_rate
FROM tipped GROUP BY band ORDER BY band;