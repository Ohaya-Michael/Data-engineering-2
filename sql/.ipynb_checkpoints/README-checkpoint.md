# SQL analytics on NYC taxi trips
 
Seven SQL files answer business questions about **2,964,624 yellow-taxi trips from January 2024**. DuckDB reads the TLC Parquet file directly, with no database server and no loading step. The answers cover where demand comes from, how people pay and tip, which zones are busy every single day, and how the query engine executes a filter. This is module F2 of my Data Engineering & Data Science course.
 
**Headline findings**
 
- **Manhattan is the taxi market.** 89% of pickups start there, and 2.49 million trips both start and end there.
- **Short trips tip best, in relative terms.** The median card tip is 32% of the fare under 1 mile and 22% over 10 miles.
- **Weekday totals mislead without normalising.** January 2024 had five Mondays, Tuesdays and Wednesdays but four of every other day. Per day, Manhattan is busiest on Saturdays and Thursdays (about 96,500 pickups) and quietest on Mondays (about 70,300).
- **DuckDB pushes the filter into the Parquet scan and reads only one column.** The whole query takes 0.11 s on 2.9 million rows.
 
## Run it
 
```bash
# once: the DuckDB CLI (macOS/Linux; Windows: winget install DuckDB.cli)
curl https://install.duckdb.org | sh
 
# data: January 2024 yellow-taxi trips and the zone lookup
curl -L -o raw/yellow_tripdata_2024-01.parquet \
  https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2024-01.parquet
curl -L -o raw/taxi_zone_lookup.csv \
  https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv
 
# views first, then any query file
duckdb course.duckdb < sql/00_views.sql
duckdb course.duckdb < sql/f2_step2.sql
```
 
| File | Technique | Question |
|---|---|---|
| `00_views.sql` | Views over Parquet and CSV | What is in the data? |
| `f2_step2.sql` | Aggregation, `HAVING` | How many trips, how far, how much revenue; how do people pay? |
| `f2_step3.sql` | Inner, anti- and self-joins | Where do trips start and go; which zones never see a pickup? |
| `f2_step4.sql` | CTEs, `CASE` | Does the tip rate depend on trip length? |
| `f2_step5.sql` | Window functions | Daily trend, change vs yesterday, 7-day average, running total |
| `f2_step6.sql` | `QUALIFY`, gaps and islands, `PIVOT` | Duplicates, consistently busy zones, demand by weekday |
| `f2_step7.sql` | `EXPLAIN ANALYZE` | How does DuckDB execute a filtered aggregate? |
 
The view reads `raw/yellow_tripdata_2024-*.parquet`, so adding more months needs no SQL change.
 
## Results
 
### 1. The data, the totals and the boroughs
 
![Schema, totals, payment mix and pickups by borough](images/01_schema_totals_boroughs.png)
 
- **Schema.** There are 19 columns: timestamps, zone ids, distance and seven money fields.
- **Totals.** 2,872,021 trips have a positive distance and amount. They average 3.73 miles and bring in $78.5 million.
- **Payment.** Card is the norm: 2.32 million trips (78%) are paid by credit card and 439,191 in cash. 140,162 trips are type 0, which the TLC dictionary lists as flex fare.
- **Boroughs.** Manhattan has 2,646,948 pickups (89%) and Queens 273,128, mostly from the JFK and LaGuardia airports. Staten Island has 72 pickups in the whole month.
 
### 2. Joins, tipping and duplicates
 
![Zones without pickups, borough-to-borough flows, tip rate by distance, deduplication](images/02_joins_tip_bands_dedup.png)
 
- **Zones with no pickups (anti-join).** Five zones had none in January: three parks (Great Kills, Freshkills, Arden Heights) and the two Governor's Island/Ellis Island/Liberty Island zones. An inner join would have hidden them silently.
- **Flows (self-join on the zone table).** After Manhattan → Manhattan (2.49 million trips), the busiest flow is Queens → Manhattan at 150,203 trips, about twice the 76,535 trips in the opposite direction. That gap fits airport arrivals heading into the city.
- **Tip rate by distance (card trips only, because cash tips are not recorded):**
 
  | Distance | Trips | Median tip / fare |
  |---|---:|---:|
  | 0–1 mi | 523,325 | 32.3% |
  | 1–3 mi | 1,169,281 | 26.6% |
  | 3–10 mi | 424,826 | 23.5% |
  | 10+ mi | 180,958 | 22.4% |
 
  Riders tend to tip fixed amounts or the default app percentages, so on a small fare the same tip is a larger share. In the query output `10+ mi` sorts before `3-10 mi` because the band labels sort as text. Ordering by the lower bound of each band fixes that.
- **Deduplication.** Keeping one row per vendor, pickup second and pickup zone leaves 2,885,800 of 2,964,624 rows. 78,824 rows (2.7%) share that key with another row. They are candidates for duplicates, not proof: the TLC also records corrections as extra rows. The next step is to look at a sample before dropping anything.
 
### 3. Zones that are busy every day, and demand by weekday
 
![Gaps and islands result and borough-by-weekday pivot](images/03_islands_pivot.png)
 
- **Gaps and islands.** At least ten zones had more than 500 pickups on every one of January's 31 days: 68, 107, 140, 141, 142, 186, 236, 238, 246 and 262. With one month loaded, 31 days is the maximum, so they tie. The query becomes more telling once more months are added.
- **Pivot by weekday.** The raw totals favour Monday to Wednesday, which occur five times in January 2024 rather than four. Divided by the number of occurrences:
 
  | Average pickups per day | Mon | Tue | Wed | Thu | Fri | Sat | Sun |
  |---|---:|---:|---:|---:|---:|---:|---:|
  | Manhattan | 70,291 | 82,589 | 88,812 | 96,496 | 92,130 | **96,798** | 74,200 |
  | Queens | **9,868** | 8,742 | 8,727 | 9,066 | 8,471 | 7,200 | 9,376 |
 
  Manhattan peaks Thursday to Saturday, the commute and nightlife days. Queens peaks on Mondays and Sundays, when people travel to and from the airports. Monday also includes the New Year's Day holiday.
 
### 4. How DuckDB executes the query
 
![EXPLAIN ANALYZE of a filtered count per pickup zone](images/04_explain_analyze.png)
 
The query counts pickups per zone from 15 January onwards.
 
| Operator | Rows out | Time | What it shows |
|---|---:|---:|---|
| Table scan (`READ_PARQUET`) | 1,678,072 | 110 ms | The date filter runs **inside the scan**, and only `PULocationID` is read (projection pushdown), so only 14.9 MB is read |
| Projection | 1,678,072 | 0 ms | Passes the one column through |
| Hash group by | 255 | 20 ms | One row per zone with pickups after 15 January |
 
- **Most expensive operator:** the scan, at about 85% of the time. Aggregating 1.7 million rows is cheap; reading them is what costs.
- **Row groups scanned: 3 / 3.** The file's row groups each hold trips from across the whole month, so their min/max statistics cannot skip any of them. Sorting the data by pickup time, or partitioning it by date (module DE2), would let DuckDB skip roughly half the file for this filter.
 
## What I practised
 
- Joins that reveal problems (anti-joins), not just ones that combine tables
- Window functions and `QUALIFY` for ranking, deduplication and gaps and islands
- `PIVOT` for wide reports, and normalising counts before comparing them
- Reading a query plan: pushdown, projections and where the time goes
 
## Next steps
 
- Load the rest of 2024 and rerun the gaps-and-islands query, so the ties break
- Sample the 78,824 duplicate-key rows to decide whether they are true duplicates
- Rewrite the data partitioned by day and compare the `EXPLAIN ANALYZE` plans
- Practise: 40 medium problems on DataLemur, StrataScratch or LeetCode SQL 50
 