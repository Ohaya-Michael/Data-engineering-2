-- deduplicate: keep the latest record per key
SELECT * FROM trips
QUALIFY ROW_NUMBER() OVER (
  PARTITION BY VendorID, tpep_pickup_datetime, PULocationID
  ORDER BY tpep_dropoff_datetime DESC) = 1;

-- gaps and islands: longest run of consecutive days with > 500 pickups per zone
WITH daily AS (
  SELECT PULocationID AS zone, CAST(tpep_pickup_datetime AS DATE) AS d, COUNT(*) AS n
  FROM trips GROUP BY ALL HAVING COUNT(*) > 500
), grp AS (
  SELECT zone, d,
         d - CAST(ROW_NUMBER() OVER (PARTITION BY zone ORDER BY d) AS INTEGER) AS island
  FROM daily
)
SELECT zone, MIN(d) AS from_d, MAX(d) AS to_d, COUNT(*) AS days
FROM grp GROUP BY zone, island
QUALIFY ROW_NUMBER() OVER (PARTITION BY zone ORDER BY COUNT(*) DESC) = 1
ORDER BY days DESC LIMIT 10;

-- pivot: trips per borough by weekday
PIVOT (SELECT z.Borough, dayname(tpep_pickup_datetime) AS dow
       FROM trips t JOIN zones z ON t.PULocationID = z.LocationID)
ON dow USING COUNT(*);