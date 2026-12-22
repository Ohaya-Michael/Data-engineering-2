-- the SCD2 merge: run it every time a new lookup file arrives
UPDATE dim_zone d SET valid_to = CURRENT_DATE - 1, is_current = FALSE
FROM stg_zone s
WHERE d.zone_id = s.zone_id AND d.is_current
  AND (d.borough, d.zone, d.service_zone) IS DISTINCT FROM (s.borough, s.zone, s.service_zone);

INSERT INTO dim_zone (zone_id, borough, zone, service_zone, valid_from)
SELECT s.zone_id, s.borough, s.zone, s.service_zone, CURRENT_DATE
FROM stg_zone s
LEFT JOIN dim_zone d ON d.zone_id = s.zone_id AND d.is_current
WHERE d.zone_id IS NULL;