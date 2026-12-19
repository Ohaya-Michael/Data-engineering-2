# data-course

![CI](https://github.com/Ohaya-Michael/Data-engineering-2/actions/workflows/ci.yml/badge.svg)

A hands-on data engineering and data science project built on **NYC yellow-taxi trips** (2,964,624 trips in January 2024). The project grows module by module: tested Python, SQL analytics, then containers and Postgres, and later a lakehouse, Spark, dbt, orchestration, streaming, machine learning and MLOps. Each module leaves working code in this one repository.

**Current state:** Foundations F1 to F3 are complete. The cleaner is tested and runs as a command and in a container, the SQL module answers seven business questions, a Compose stack bulk-loads all trips into Postgres, every push runs CI on GitHub, and cleaned data is stored in Amazon S3. Next up: F4, maths and statistics.

## What is in the repository today

| Area | What it does | Where |
|---|---|---|
| **Python package** | Cleans a TLC trip file with tested, typed functions; reports how many rows each rule removes | `src/data_course/clean.py` |
| **Command-line tool** | `taxi-clean <input.parquet> <output.parquet>` with logging | `src/data_course/cli.py` |
| **SQL analytics** | Seven DuckDB queries: aggregation, joins, CTEs, window functions, gaps and islands, `PIVOT`, query plans. Results and findings are in [`sql/README.md`](sql/README.md) | `sql/` |
| **Container** | Multi-stage Docker image of the cleaner | `Dockerfile`, `.dockerignore` |
| **Database stack** | Postgres 16 and pgAdmin in Docker Compose | `docker-compose.yml` |
| **Bulk loader** | Streams the Parquet file into Postgres with `COPY`, 200,000 rows at a time, keeping integer columns nullable | `src/data_course/load_pg.py` |
| **Task runner** | One entry point for setup, the database stack, loading, tests and linting | `Makefile` |
| **Quality gates** | pytest, Ruff lint and format, pre-commit hooks | `tests/`, `.pre-commit-config.yaml` |
| **Continuous integration** | GitHub Actions runs lint and tests, and builds the Docker image, on every push and pull request | `.github/workflows/ci.yml` |
| **Cloud storage** | Cleaned Parquet files in an Amazon S3 bucket (`eu-north-1`), managed with the AWS CLI under a spend limit | `s3://michael-ohaya-course-lake/clean/` |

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
├── .pre-commit-config.yaml Ruff checks before every commit
├── pyproject.toml, uv.lock dependencies, managed with uv
└── .github/workflows/ci.yml  CI: lint, tests, Docker build
```

## Getting started

### Requirements

- Linux, macOS or Windows with WSL 2
- [uv](https://docs.astral.sh/uv/) (it installs Python 3.12 for the project)
- Docker with the Compose plugin (Docker Desktop on Windows/macOS)
- The [DuckDB CLI](https://duckdb.org/docs/installation/) for the SQL module
- `make` (`sudo apt install make`)
- For the cloud step only: an AWS account and the [AWS CLI v2](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html)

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

### Everyday tasks with make

```bash
make setup     # install dependencies and the pre-commit hooks
make up        # start Postgres and pgAdmin, wait until healthy
make load      # bulk-load January 2024 into Postgres
make test      # pytest with coverage
make lint      # Ruff lint and format check
make down      # stop the stack
```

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

### Continuous integration

`.github/workflows/ci.yml` runs two jobs on GitHub for every push and pull request:

- **test**: installs the project with uv, runs Ruff and the pytest suite
- **image**: builds the Docker image, so a broken `Dockerfile` is caught before anyone pulls it

The badge at the top of this README shows the result of the latest run on `main`.

### Store data in the cloud (Amazon S3)

```bash
aws configure                              # access key of a programmatic IAM user, region eu-north-1
aws sts get-caller-identity                # check which account and user the CLI uses

aws s3 mb s3://michael-ohaya-course-lake --region eu-north-1
aws s3 cp lake/clean_2024-01.parquet s3://michael-ohaya-course-lake/clean/
aws s3 ls s3://michael-ohaya-course-lake/clean/

aws s3 rb s3://michael-ohaya-course-lake --force   # clean up when no longer needed
```

Bucket names are global across AWS, so use your own name. The account is an AWS project account: its organization only allows certain regions, so creating the bucket in `eu-central-1` is refused by a service control policy, while `eu-north-1` (Stockholm) works. A spend limit in AWS Settings caps costs.

## Design decisions

- **One repository, one package.** All code lives in `src/data_course` and is installed in editable mode, so notebooks, scripts, tests and the CLI import the same functions.
- **Data stays out of Git.** Raw and generated files are ignored and re-downloadable. The repository holds only code, configuration and documentation.
- **Columnar files over CSV.** Parquet keeps types and lets DuckDB and Polars read only the columns and rows a query needs.
- **`COPY` for bulk loads.** Multi-row `INSERT` statements hit Postgres's limit of 65,535 parameters per statement and are slow. `COPY` loads 200,000 rows per batch without that limit.
- **Credentials never touch the repository.** AWS keys live in `~/.aws/credentials`, the Postgres address comes from the `PG_URL` environment variable, and `.env` is ignored by Git. The CLI uses a programmatic-only IAM user, and the sign-in is protected with MFA.
- **Guardrails before resources.** The spend limit was set before the first bucket, and every cloud resource has a matching delete command.
- **Nullable integers end to end.** Columns such as `passenger_count` have missing values. Loading them as pandas `Int64` keeps them integers in Postgres instead of floats like `6.0`.

## Roadmap

| Module | Topic | Status |
|---|---|---|
| F1 | Python for data: package, cleaning, tests, CLI | Done |
| F2 | SQL from basics to window functions and query plans | Done |
| F3 | Linux, Git, Docker, Postgres, CI, cloud basics | Done |
| F4 | Maths and statistics in NumPy | Next |
| DE1–DE8 | Modelling, lakehouse, Spark, dbt, Airflow, Kafka, Terraform, data quality | Planned |
| DS1–DS8 | EDA, experiments, ML, forecasting, deep learning, LLMs, MLOps | Planned |
| I1–I2 | Feature store, responsible data | Planned |

## Data source

NYC Taxi & Limousine Commission, [TLC Trip Record Data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page), and the TLC taxi zone lookup table.

## Author

Michael Ohaya · [github.com/Ohaya-Michael](https://github.com/Ohaya-Michael)
