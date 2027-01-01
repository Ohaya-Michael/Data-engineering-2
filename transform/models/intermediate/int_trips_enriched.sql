-- models/intermediate/int_trips_enriched.sql
select t.*,
       date_trunc('hour', t.pickup_at)                                       as pickup_hour_ts,
       {{ dbt.datediff('t.pickup_at', 't.dropoff_at', 'second') }} / 60.0    as duration_min,
       z.borough as pickup_borough, z.zone as pickup_zone
from {{ ref('stg_trips') }} t
left join {{ ref('taxi_zone_lookup') }} z on z.locationid = t.pickup_zone_id
