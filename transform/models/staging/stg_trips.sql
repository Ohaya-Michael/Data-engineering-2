
with source as (select * from {{ source('raw', 'yellow_trips') }}),
renamed as (
    select
        {{ dbt_utils.generate_surrogate_key(['vendorid', 'tpep_pickup_datetime',
              'tpep_dropoff_datetime', 'pulocationid', 'dolocationid', 'total_amount']) }} as trip_id,
        vendorid::int              as vendor_id,
        tpep_pickup_datetime       as pickup_at,
        tpep_dropoff_datetime      as dropoff_at,
        pulocationid::int          as pickup_zone_id,
        dolocationid::int          as dropoff_zone_id,
        payment_type::int          as payment_type,
        trip_distance              as distance_mi,
        fare_amount                as fare,
        tip_amount                 as tip,
        total_amount               as total
    from source
    where trip_distance > 0 and total_amount > 0 and tpep_dropoff_datetime > tpep_pickup_datetime
)
select * from renamed
qualify row_number() over (partition by trip_id order by pickup_at) = 1
