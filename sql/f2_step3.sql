-- pickups per borough
SELECT z.Borough, COUNT(*) AS trips
FROM trips t
JOIN zones z ON t.PULocationID = z.LocationID
GROUP BY z.Borough ORDER BY trips DESC;

-- zones with no pickups at all (LEFT JOIN + IS NULL = anti-join)
SELECT z.LocationID, z.Zone
FROM zones z
LEFT JOIN (SELECT DISTINCT PULocationID FROM trips) t ON t.PULocationID = z.LocationID
WHERE t.PULocationID IS NULL;

-- origin-destination pairs between boroughs (join the same table twice)
SELECT pu.Borough AS from_b, dz.Borough AS to_b, COUNT(*) AS trips
FROM trips t
JOIN zones pu ON t.PULocationID = pu.LocationID
JOIN zones dz ON t.DOLocationID = dz.LocationID
GROUP BY ALL ORDER BY trips DESC LIMIT 10;