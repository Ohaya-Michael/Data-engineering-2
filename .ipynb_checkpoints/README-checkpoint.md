# data-course

![CI](https://github.com/Ohaya-Michael/Data-engineering-2/actions/workflows/ci.yml/badge.svg)

A hands-on data engineering and data science project built on **NYC yellow-taxi trips** (2,964,624 trips in January 2024). The project grows module by module: tested Python, SQL analytics, then containers and Postgres, and later a lakehouse, Spark, dbt, orchestration, streaming, machine learning and MLOps. Each module leaves working code in this one repository.

**Current state:** Foundations F1 to F3 and the data engineering modules DE1 to DE3 are complete. The cleaner is tested and runs as a command and in a container, the SQL module answers seven business questions, a Compose stack bulk-loads all trips into Postgres, every push runs CI on GitHub, and cleaned data is stored in Amazon S3. On top of the raw trips sits a Kimball star schema with a history-keeping zone dimension (DE1). The data is also stored as partitioned Parquet, Delta and Iceberg tables, locally and in S3-compatible object storage (DE2), and processed with Apache Spark, including broadcast joins, skew fixes and a comparison with DuckDB and Polars (DE3). Next up: DE4, ingestion and transformation with dlt and dbt.

## What is in the repository today

| Area | What it does | Where |
|---|---|---|
| **Python package** | Cleans a TLC trip file with tested, typed functions; reports how many rows each rule removes | `src/data_course/clean.py` |
| **Command-line tool** | `taxi-clean <input.parquet> <output.parquet>` with logging | `src/data_course/cli.py` |
| **SQL analytics** | Seven DuckDB queries: aggregation, joins, CTEs, window functions, gaps and islands, `PIVOT`, query plans. Results and findings are in [`sql/README.md`](sql/README.md) | `sql/` |
| **Container** | Multi-stage Docker image of the cleaner | `Dockerfile`, `.dockerignore` |
| **Database stack** | Postgres 16 and pgAdmin in Docker Compose | `docker-compose.yml` |
| **Bulk loader** | Streams the Parquet file into Postgres with `COPY`, 200,000 rows at a time, keeping integer columns nullable | `src/data_course/load_pg.py` |
| **Lakehouse storage (DE2)** | A benchmark of CSV vs Parquet codecs; date-partitioned Parquet with partition pruning; a Delta table with time travel, schema evolution, `MERGE` and compaction; an Iceberg table with a local catalog; MinIO as local S3 | `src/data_course/bench_formats.py`, `notebooks/de2.ipynb`, `docker-compose.yml` |
| **Spark batch processing (DE3)** | PySpark over six months of trips: lazy plans, broadcast joins, a skewed join fixed by broadcast, salting and Adaptive Query Execution, partitioned output, and the same aggregation timed in DuckDB and Polars | `notebooks/de3.ipynb` |
| **Star schema (DE1)** | A dimensional model in Postgres: `fct_trip` (one row per completed trip) with date, zone and payment dimensions. The zone dimension keeps every historical version (SCD type 2) | `sql/de1_*.sql`, `docs/model.md` |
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
│   ├── load_pg.py          Parquet -> Postgres bulk loader (COPY)
│   └── bench_formats.py    DE2: file-format benchmark
├── tests/                  pytest suite
├── sql/
│   ├── 00_views.sql, f2_step*.sql    F2: DuckDB analytics (README with results, images/)
│   ├── de1_dims.sql                  DE1: date and payment dimensions
│   ├── de1_zone_setup.sql            DE1: zone dimension and staging table
│   ├── de1_zone_merge.sql            DE1: SCD2 merge, safe to rerun
│   ├── de1_fact.sql                  DE1: fact table, rerunnable, filters impossible trips
│   └── de1_queries.sql               DE1: example analyses on the star schema
├── docs/model.md           grain statement and star schema diagram
├── notebooks/
│   ├── de2.ipynb           DE2: partitioning, Delta, Iceberg, MinIO / S3
│   └── de3.ipynb           DE3: Spark plans, joins, skew, partitioned output
├── raw/                    downloaded source data (not in Git)
├── lake/                   generated data (not in Git)
│   ├── bench/              DE2: the same data as CSV and Parquet (snappy, zstd)
│   ├── trips_by_day/       DE2: Parquet partitioned by pickup_date
│   ├── trips_delta/        DE2: Delta table (versions, MERGE, compaction)
│   ├── iceberg/            DE2: Iceberg warehouse and SQLite catalog
│   └── gold/daily_borough/ DE3: Spark output, partitioned by pickup_date
├── Dockerfile              image of the cleaner
├── .dockerignore
├── docker-compose.yml      Postgres, pgAdmin and MinIO (local S3)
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
- Java 17 or 21 for Spark (`sudo apt install openjdk-17-jdk-headless`)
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

### Build the star schema (DE1)

Run in this order, with the stack up and `yellow_trips` loaded. The `db` service mounts `./raw` read-only at `/raw`, so Postgres can read the zone lookup CSV.

```bash
PSQL="docker compose exec -T db psql -U de -d course"

$PSQL < sql/de1_dims.sql                     # dim_date (2023–2026) and dim_payment
$PSQL < sql/de1_zone_setup.sql               # dim_zone and stg_zone (once)
docker compose exec db psql -U de -d course \
  -c "\copy stg_zone FROM '/raw/taxi_zone_lookup.csv' CSV HEADER"     # COPY 265
$PSQL < sql/de1_zone_merge.sql               # SCD2 merge; rerun whenever the lookup changes
$PSQL < sql/de1_fact.sql                     # fct_trip for January 2024
$PSQL -P pager=off < sql/de1_queries.sql     # example analyses
```

To see SCD type 2 at work, rename a zone in staging and merge again. The dimension then holds both versions, and each trip joins to the name that was valid on its pickup date:

```bash
docker compose exec db psql -U de -d course -c "UPDATE stg_zone SET zone='JFK Intl' WHERE zone_id=132"
$PSQL < sql/de1_zone_merge.sql               # UPDATE 1, INSERT 0 1
docker compose exec db psql -U de -d course -c "SELECT * FROM dim_zone WHERE zone_id=132 ORDER BY zone_sk"
```

To browse the tables in pgAdmin (http://localhost:8081), register a server with host `db`, port `5432`, user and password `de`.

### Lakehouse storage (DE2)

Months February to June are needed too; download them like January. Then:

```bash
uv run python -m data_course.bench_formats     # size and speed: CSV vs Parquet (snappy, zstd)
uv add deltalake "pyiceberg[sql-sqlite,pyarrow]"
uv run jupyter lab                              # notebooks/de2.ipynb: partitioning, Delta, Iceberg
```

Local object storage runs in Compose. The `minio/minio` image was removed from Docker Hub in 2026, so the stack uses Chainguard's free build (`cgr.dev/chainguard/minio`). The bucket is created with the AWS CLI through a separate profile:

```bash
docker compose up -d minio
aws configure set aws_access_key_id minio --profile minio
aws configure set aws_secret_access_key minio12345 --profile minio
aws configure set region us-east-1 --profile minio
aws --profile minio --endpoint-url http://localhost:9000 s3 mb s3://lake
aws --profile minio --endpoint-url http://localhost:9000 s3 ls s3://lake/bronze/
```

DuckDB then writes to and reads from `s3://lake/...` with an S3 secret pointing at `localhost:9000`. The same notebook code works against AWS S3 by switching to a `credential_chain` secret in `eu-north-1`.

### Spark batch processing (DE3)

```bash
java -version                                   # Java 17 or 21
uv add pyspark
uv run jupyter lab                              # notebooks/de3.ipynb
```

While the notebook's kernel runs, the Spark UI at http://localhost:4040 shows jobs, stages, shuffles and the task-time spread of the skewed join. The daily borough aggregate is written to `lake/gold/daily_borough/`, partitioned by `pickup_date`.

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
- **Grain first.** The fact table's grain was written down before any SQL: one row per completed trip. Every column is either a fact measured at that grain or a key to a dimension.
- **Surrogate keys and history (SCD type 2).** Zones get a surrogate key per version, plus `valid_from`, `valid_to` and `is_current`. A renamed zone closes the old row and opens a new one, so old trips keep the name that was true then.
- **Validate before the fact table.** The raw data contains meter glitches of several hundred thousand miles. The fact load keeps only plausible trips (under 200 miles, under 3 hours, total under $5,000), which also keeps every value inside its column's `NUMERIC` precision.
- **Columnar and partitioned storage.** Parquet with zstd is several times smaller than CSV and reads one column without touching the others. Partitioning by day lets a one-day query read one folder, while partitioning by hour would create thousands of tiny files.
- **Table formats over loose files.** Delta and Iceberg add atomic commits, history and schema evolution on top of plain Parquet. Which one to use usually depends on the platform: Databricks favours Delta, while Snowflake and AWS favour Iceberg.
- **The right engine for the size.** Six months (about 20 million rows) take seconds in DuckDB and Polars on a laptop. Spark is for data or concurrency that outgrows one machine, or for platforms that already run Spark.
- **Broadcast small tables, fix skew.** Joining trips to the 265-row zone table is a broadcast join, so the big table is never shuffled for it. Hot zones such as the airports overload one task in a plain sort-merge join; broadcasting, salting or AQE's skew handling spreads the work.
- **Every script can be rerun.** The fact script drops and rebuilds its table, and the SCD2 merge changes nothing when nothing changed. Rerunning is always safe.
- **Nullable integers end to end.** Columns such as `passenger_count` have missing values. Loading them as pandas `Int64` keeps them integers in Postgres instead of floats like `6.0`.

## What I learned

**DE3: batch processing with Spark**
- Spark's model: a driver, executors and partitions; lazy transformations versus actions that start jobs
- Reading plans with `explain(mode="formatted")`: scans, `BroadcastHashJoin`, partial and final `HashAggregate`, and the `Exchange` that marks a shuffle
- Finding skew in the Spark UI (max task time far above the median) and fixing it three ways: broadcast, salting, and Adaptive Query Execution
- Writing partitioned output, and confirming partition pruning through `PartitionFilters` in the plan
- When Spark is not worth it: DuckDB and Polars handle 20 million rows on one machine in seconds

**DE2: storage, file formats and the lakehouse**
- Row versus columnar formats, compression codecs, and measuring them instead of guessing
- Partitioning, predicate pushdown and the small-files problem
- Delta Lake: versions and time travel, schema evolution, `MERGE` upserts, `OPTIMIZE` compaction and `VACUUM`
- Apache Iceberg with a SQL catalog, and why catalogs matter
- S3-compatible object storage: MinIO locally, the AWS CLI with `--endpoint-url` and profiles, DuckDB's `httpfs` secrets, and the same code against real S3
- Keeping up with changing tools: replacing the removed `minio/minio` image, and DuckDB's newer API (`execute().fetchone()` instead of `sql().fetchone()`)
- Why Jupyter needs the project root as its working folder for relative paths

**DE1: data modelling and warehousing**
- The difference between OLTP and OLAP modelling, and why analytics tables are denormalised into stars
- Declaring the grain of a fact table and separating facts from dimensions
- Generating a date dimension with `generate_series` instead of maintaining it by hand
- Implementing SCD type 2 with an idempotent `UPDATE` + `INSERT` merge, and joining facts to the version valid on the event date
- Why the first versions of a dimension need a `valid_from` before any change happens (back-dating)
- Reading Postgres errors such as `numeric field overflow` as data-quality signals rather than type problems
- Running SQL in a container three ways: a file with `psql -T <`, inline with `-c`, and interactively, plus pgAdmin's Query Tool

**F3: Linux, Git, Docker and the cloud**
- Multi-stage Docker builds, `.dockerignore`, and why the image needs `README.md` for the package build
- Compose networking: services reach each other by name (`db`), the host reaches them through mapped ports
- Bulk-loading Postgres with `COPY`, and its 65,535-parameter limit for multi-row `INSERT`
- AWS account security (MFA, a programmatic-only IAM user) and service control policies that restrict regions

## Roadmap

| Module | Topic | Status |
|---|---|---|
| F1 | Python for data: package, cleaning, tests, CLI | Done |
| F2 | SQL from basics to window functions and query plans | Done |
| F3 | Linux, Git, Docker, Postgres, CI, cloud basics | Done |
| F4 | Maths and statistics in NumPy | Planned |
| DE1 | Data modelling: star schema, SCD type 2, fact loading | Done |
| DE2 | Storage, file formats and the lakehouse (Parquet, Delta, Iceberg, MinIO) | Done |
| DE3 | Batch processing with Spark (joins, skew, partitioning) | Done |
| DE4 | Ingestion and transformation: dlt and dbt | Next |
| DE5–DE8 | Airflow, Kafka, Terraform, data quality | Planned |
| DS1–DS8 | EDA, experiments, ML, forecasting, deep learning, LLMs, MLOps | Planned |
| I1–I2 | Feature store, responsible data | Planned |

## Data source

NYC Taxi & Limousine Commission, [TLC Trip Record Data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page), and the TLC taxi zone lookup table.

## Author

Michael Ohaya · [github.com/Ohaya-Michael](https://github.com/Ohaya-Michael)