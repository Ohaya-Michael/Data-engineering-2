{{ config(materialized='incremental', unique_key='trip_id') }}
select * from {{ ref('int_trips_enriched') }}
where duration_min between 1 and 180
{% if is_incremental() %}
  and pickup_at > (select max(pickup_at) from {{ this }})
{% endif %}
