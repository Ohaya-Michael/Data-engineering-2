.PHONY: setup up down load test lint
setup: ; uv sync && uv run pre-commit install
up:    ; docker compose up -d --wait
down:  ; docker compose down
load:  ; uv run python -m data_course.load_pg raw/yellow_tripdata_2024-01.parquet
test:  ; uv run pytest -q --cov=src
lint:  ; uv run ruff check . && uv run ruff format --check .
