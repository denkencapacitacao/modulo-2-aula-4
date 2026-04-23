import json, os, time
from pathlib import Path
from kafka import KafkaProducer

INPUT_DIR = Path(os.getenv("INPUT_DIR", "/data/input"))
KAFKA_BROKER = os.getenv("KAFKA_BROKER", "kafka:9092")
KAFKA_TOPIC = os.getenv("KAFKA_TOPIC", "raw-data")
POLL_INTERVAL = float(os.getenv("POLL_INTERVAL", "2"))

def connect_producer():
    while True:
        try:
            return KafkaProducer(
                bootstrap_servers=KAFKA_BROKER,
                value_serializer=lambda value: json.dumps(value).encode("utf-8"),
            )
        except Exception as exc:
            print(f"[monitor] kafka unavailable: {exc}")
            time.sleep(3)

producer = connect_producer()
seen = set()
INPUT_DIR.mkdir(parents=True, exist_ok=True)
print(f"[monitor] watching {INPUT_DIR}")

while True:
    for path in sorted(INPUT_DIR.glob("*.json")):
        key = str(path.resolve())
        if key in seen:
            continue
        try:
            with path.open("r", encoding="utf-8") as file:
                data = json.load(file)
            payload = {
                "filename": path.name,
                "source_path": str(path),
                "data": data,
                "ingested_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            }
            producer.send(KAFKA_TOPIC, payload)
            producer.flush()
            seen.add(key)
            print(f"[monitor] published {path.name}")
        except Exception as exc:
            print(f"[monitor] failed for {path.name}: {exc}")
    time.sleep(POLL_INTERVAL)
