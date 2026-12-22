# Data model: taxi trips star schema (DE1)

## Grain

| | |
|---|---|
| **Business process** | A passenger taxi trip |
| **Grain** | One row per completed trip, as recorded by the meter |
| **Facts** | distance, duration, fare, tip, total |
| **Dimensions** | date, pickup zone, dropoff zone, payment type; the time of day is kept on the fact as `pickup_hour` |

## Star schema

```mermaid
erDiagram
    dim_date ||--o{ fct_trip : "pickup date"
    dim_zone ||--o{ fct_trip : "pickup zone"
    dim_zone ||--o{ fct_trip : "dropoff zone"
    dim_payment ||--o{ fct_trip : "paid with"

    fct_trip {
        bigint    trip_sk          PK "surrogate key"
        int       pickup_date_key  FK "dim_date"
        int       pickup_zone_sk   FK "dim_zone, version valid on the pickup date"
        int       dropoff_zone_sk  FK "dim_zone, version valid on the pickup date"
        smallint  payment_key      FK "dim_payment"
        timestamp pickup_at
        smallint  pickup_hour
        numeric   duration_min     "1 to 180"
        numeric   distance_mi      "under 200"
        numeric   fare
        numeric   tip
        numeric   total            "under 5,000"
    }

    dim_date {
        int      date_key     PK "YYYYMMDD, e.g. 20240115"
        date     full_date
        smallint day_of_week  "1 = Monday"
        boolean  is_weekend
        smallint month
        text     month_name
        smallint year
    }

    dim_zone {
        int     zone_sk      PK "surrogate key, one per version"
        int     zone_id      "natural key: TLC LocationID"
        text    borough
        text    zone
        text    service_zone
        date    valid_from   "SCD type 2"
        date    valid_to     "9999-12-31 while current"
        boolean is_current
    }

    dim_payment {
        smallint payment_key  PK "TLC payment_type"
        text     description  "Credit card, Cash, ..."
    }
```

## How the tables are loaded

```mermaid
flowchart LR
    P[yellow_tripdata Parquet] -->|load_pg.py, COPY| Y[(yellow_trips)]
    C[taxi_zone_lookup.csv] -->|psql \copy| S[(stg_zone)]
    G[generate_series] --> D[(dim_date)]
    V[fixed values] --> PM[(dim_payment)]
    S -->|de1_zone_merge.sql, SCD2| Z[(dim_zone)]
    Y -->|de1_fact.sql, filters impossible trips| F[(fct_trip)]
    D --> F
    Z --> F
    PM --> F
```

## Design notes

- **SCD type 2 on zones.** A renamed zone closes the old row (`valid_to` = the day before, `is_current` = false) and inserts a new one. Fact rows join to the zone version whose `valid_from`–`valid_to` range contains the pickup date, so history never changes retroactively.
- **Surrogate keys** (`zone_sk`, `trip_sk`) are independent of source IDs. That allows several versions of one zone and protects the model from changes in the source system.
- **Role-playing dimension.** `dim_zone` is used twice, once as the pickup zone and once as the dropoff zone, through two foreign keys.
- **The date dimension is generated** for 2023–2026 with `generate_series`, so weekend and month analyses need no date functions in queries.
- **Validation before loading.** Trips over 200 miles, over 3 hours or over $5,000 are meter glitches, and are excluded before they reach the fact table.