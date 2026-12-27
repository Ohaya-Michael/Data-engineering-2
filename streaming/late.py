# streaming/late.py: send one event 5 minutes late and one 30 minutes late
import json
from datetime import datetime, timedelta
from confluent_kafka import Producer

p = Producer({"bootstrap.servers": "localhost:9092"})
latest = datetime(2024, 1, 15, 23, 59)  # end of the replayed day
for minutes_late in (5, 30):
    t = latest - timedelta(minutes=minutes_late)
    p.produce(
        "rides",
        key="132",
        value=json.dumps(
            {
                "ride_id": f"late{minutes_late}",
                "zone": 132,
                "fare": 99.0,
                "event_time": t.isoformat(),
            }
        ),
    )
p.flush()
