-- qualify row_number() over (partition by trip_id ordew', 'weather_hourly') }}

select cast(time as timestamp) as hour_ts, temp_c, precip_mm
from {{ source('raw', 'weather_hourly') }}