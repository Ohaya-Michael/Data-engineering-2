with demand as (
    select pickup_hour_ts as hour_ts, pickup_borough, count(*) as trips
    from {{ ref('fct_trips') }} group by 1, 2
)
select d.*, w.temp_c, w.precip_mm, w.precip_mm > 0.5 as is_raining
from demand d left join {{ ref('stg_weather') }} w using (hour_ts)