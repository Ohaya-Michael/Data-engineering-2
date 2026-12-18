# data-course
 
![CI](https://github.com/Ohaya-Michael/Data-engineering-2/actions/workflows/ci.yml/badge.svg)
 
A hands-on data engineering and data science project built on **NYC yellow-taxi trips** (2,964,624 trips in January 2024). The project grows module by module: tested Python, SQL analytics, then containers and Postgres, and later a lakehouse, Spark, dbt, orchestration, streaming, machine learning and MLOps. Each module leaves working code in this one repository.
 
**Current state:** Foundations F1 and F2 are complete. F3 (Linux, Git, Docker and the cloud) is in progress: the cleaner runs in a container, and a Compose stack bulk-loads the trips into Postgres.
 
## What is in the repository today
 
| Area | What it does | Where |
|---|---|---|
| **Python package** | Cleans a TLC trip file with tested, typed functions; reports how many rows each rule removes | `src/data_course/clean.py` |
| **Command-line tool** | `taxi-clean <input.parquet> <output.parquet>` with logging | `src/data_course/cli.py` |
| **SQL analytics** | Seven DuckDB queries: aggregation, joins, CTEs, window functions, gaps and islands, `PIVOT`, query plans. Results and findings are in [`sql/README.md`](sql/README.md) | `sql/` |
| **Container** | Multi-stage Docker image of the cleaner | `Dockerfile`, `.dockerignore` |
| **Database stack** | Postgres 16 and pgAdmin in Docker Compose | `docker-compose.yml` |
| **Bulk loader** | Streams the Parquet file into Postgres with `COPY`, 200,000 rows at a time, keeping integer columns nullable | `src/data_course/load_pg.py` |
| **Quality gates** | pytest, Ruff lint and format, pre-commit hooks, GitHub Actions CI | `tests/`, `.pre-commit-config.yaml`, `.github/workflows/` |
 
### Highlights from the SQL module
 
- **Manhattan dominates.** 89% of January pickups start there, and 2.49 million trips both start and end there.
- **Short trips tip best, relative to the fare.** The median card tip is 32% of the fare under 1 mile and 22% over 10 miles.
- **Normalise before comparing weekdays.** January 2024 had five Mondays to Wednesdays. Per day, Manhattan peaks on Saturdays and Thursdays.
- **DuckDB reads only what the query needs.** The filter is pushed into the Parquet scan, so a query over 2.9 million rows reads 14.9 MB and finishes in 0.11 s.
 
Details and screenshots: [`sql/README.md`](sql/README.md).
 
## Project structure
 
```text
data-course/
├── src/data_course/
│   ├── config.py           typed settings (paths, months)
│   ├── clean.py            cleaning rules and rule report
│   ├── cli.py              taxi-clean command
│   └── load_pg.py          Parquet -> Postgres bulk loader (COPY)
├── tests/                  pytest suite
├── sql/                    DuckDB queries, README with results, images/
├── notebooks/              exploration, one notebook per module
├── raw/                    downloaded source data (not in Git)
├── lake/                   generated data (not in Git)
├── Dockerfile              image of the cleaner
├── .dockerignore
├── docker-compose.yml      Postgres + pgAdmin
├── Makefile                one entry point for common tasks
├── pyproject.toml, uv.lock dependencies, managed with uv
└── .github/workflows/      CI
```
 
## Getting started
 
### Requirements
 
- Linux, macOS or Windows with WSL 2
- [uv](https://docs.astral.sh/uv/) (it installs Python 3.12 for the project)
- Docker with the Compose plugin (Docker Desktop on Windows/macOS)
- The [DuckDB CLI](https://duckdb.org/docs/installation/) for the SQL module
 
### Install and get the data
 
```bash
git clone https://github.com/Ohaya-Michael/Data-engineering-2.git data-course
cd data-course
uv sync                       # creates .venv with Python 3.12 and all dependencies
uv run pre-commit install     # run lint and format checks before every commit
 
mkdir -p raw lake
curl -L -o raw/yellow_tripdata_2024-01.parquet \
  https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2024-01.parquet
curl -L -o raw/taxi_zone_lookup.csv \
  https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv
```
 
## Usage
 
### Clean a month of trips
 
```bash
uv run taxi-clean raw/yellow_tripdata_2024-01.parquet lake/clean_2024-01.parquet
```
 
The log shows the row count, how many rows each cleaning rule would remove, and how many rows were written.
 
### Run the SQL analytics
 
```bash
duckdb course.duckdb < sql/00_views.sql     # views over the Parquet and CSV files
duckdb course.duckdb < sql/f2_step3.sql     # any query file
```
 
### Run the cleaner in Docker
 
```bash
docker build -t taxi-clean .
docker run --rm -v "$PWD/raw:/raw" -v "$PWD/lake:/lake" taxi-clean \
  /raw/yellow_tripdata_2024-01.parquet /lake/clean.parquet
```
 
### Load the trips into Postgres
 
```bash
docker compose up -d --wait
uv run python -m data_course.load_pg raw/yellow_tripdata_2024-01.parquet
docker compose exec db psql -U de -d course -c "select count(*) from yellow_trips"   # 2,964,624
```
 
pgAdmin runs at http://localhost:8081. If port 5432 is already used by another Postgres on your machine, map the database to another port in `docker-compose.yml` (for example `"5434:5432"`) and point the loader at it:
 
```bash
export PG_URL="postgresql+psycopg://de:de@127.0.0.1:5434/course"
```
 
### Tests and checks
 
```bash
uv run pytest -q --cov=src                       # unit tests with coverage
uv run ruff check . && uv run ruff format --check .
uv run pre-commit run --all-files
```
 
The same checks run on GitHub for every push and pull request.
 
## Design decisions
 
- **One repository, one package.** All code lives in `src/data_course` and is installed in editable mode, so notebooks, scripts, tests and the CLI import the same functions.
- **Data stays out of Git.** Raw and generated files are ignored and re-downloadable. The repository holds only code, configuration and documentation.
- **Columnar files over CSV.** Parquet keeps types and lets DuckDB and Polars read only the columns and rows a query needs.
- **`COPY` for bulk loads.** Multi-row `INSERT` statements hit Postgres's limit of 65,535 parameters per statement and are slow. `COPY` loads 200,000 rows per batch without that limit.
- **Nullable integers end to end.** Columns such as `passenger_count` have missing values. Loading them as pandas `Int64` keeps them integers in Postgres instead of floats like `6.0`.
 
## Roadmap
 
| Module | Topic | Status |
|---|---|---|
| F1 | Python for data: package, cleaning, tests, CLI | Done |
| F2 | SQL from basics to window functions and query plans | Done |
| F3 | Linux, Git, Docker, Postgres, CI, cloud basics | In progress |
| F4 | Maths and statistics in NumPy | Planned |
| DE1–DE8 | Modelling, lakehouse, Spark, dbt, Airflow, Kafka, Terraform, data quality | Planned |
| DS1–DS8 | EDA, experiments, ML, forecasting, deep learning, LLMs, MLOps | Planned |
| I1–I2 | Feature store, responsible data | Planned |
 
## Data source
 
NYC Taxi & Limousine Commission, [TLC Trip Record Data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page), and the TLC taxi zone lookup table.
 
## Author
 
Michael Ohaya · [github.com/Ohaya-Michael](https://github.com/Ohaya-Michael)
 
