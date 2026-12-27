# streaming/producer.py   (uv add confluent-kafka)
import json
import time
import polars as pl
from confluent_kafka import Producer

p = Producer(
    {"bootstrap.servers": "localhost:9092", "enable.idempotence": True, "linger.ms": 20}
)
day = (
    pl.read_parquet("raw/yellow_tripdata_2024-01.parquet")
    .filter(pl.col("tpep_pickup_datetime").dt.day() == 15)
    .sort("tpep_pickup_datetime")
    .head(50_000)
)


def delivered(err, msg):
    if err:
        print("delivery failed:", err)


for i, r in enumerate(day.iter_rows(named=True)):
    event = {
        "ride_id": f"r{i}",
        "zone": r["PULocationID"],
        "fare": r["total_amount"],
        "event_time": r["tpep_pickup_datetime"].isoformat(),
    }
    p.produce(
        "rides",
        key=str(r["PULocationID"]),
        value=json.dumps(event),
        on_delivery=delivered,
    )
    if i % 500 == 0:
        p.poll(0)
        time.sleep(0.1)
p.flush()
