with daily as (
    select cast(pickup_at as date) as d, count(*) as n from {{ ref('fct_trips') }} group by 1
), scored as (
    select d, n, median(n) over (order by d rows between 28 preceding and 1 preceding) as med
    from daily
)
select * from scored
where med is not null and abs(n - med) / med > 0.4
  and d > (select max(d) - interval 7 day from daily)        -- only alert on the last week