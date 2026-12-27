# streaming/consumer.py
import json
from collections import Counter
from confluent_kafka import Consumer

c = Consumer(
    {
        "bootstrap.servers": "localhost:9092",
        "group.id": "zone-counter",
        "auto.offset.reset": "earliest",
        "enable.auto.commit": False,
    }
)
c.subscribe(["rides"])
counts, n = Counter(), 0
try:
    while True:
        msg = c.poll(1.0)
        if msg is None or msg.error():
            continue
        counts[json.loads(msg.value())["zone"]] += 1
        n += 1
        if n % 5000 == 0:
            c.commit(asynchronous=False)  # commit after processing: at-least-once
            print(n, counts.most_common(3))
finally:
    c.close()
