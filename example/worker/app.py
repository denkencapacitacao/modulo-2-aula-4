import json, os, time
import psycopg2
from kafka import KafkaConsumer

def connect_db():
    while True:
        try:
            conn = psycopg2.connect(
                host=os.getenv("POSTGRES_HOST", "postgres"),
                port=int(os.getenv("POSTGRES_PORT", "5432")),
                dbname=os.getenv("POSTGRES_DB", "streamdb"),
                user=os.getenv("POSTGRES_USER", "streamuser"),
                password=os.getenv("POSTGRES_PASSWORD", "streampass"),
            )
            conn.autocommit = True
            return conn
        except Exception as exc:
            print(f"[worker] database unavailable: {exc}")
            time.sleep(3)

def connect_consumer():
    while True:
        try:
            return KafkaConsumer(
                os.getenv("KAFKA_TOPIC", "raw-data"),
                bootstrap_servers=os.getenv("KAFKA_BROKER", "kafka:9092"),
                group_id=os.getenv("KAFKA_GROUP_ID", "storage-group"),
                auto_offset_reset="earliest",
                enable_auto_commit=True,
                value_deserializer=lambda value: json.loads(value.decode("utf-8")),
            )
        except Exception as exc:
            print(f"[worker] kafka unavailable: {exc}")
            time.sleep(3)

conn = connect_db()
consumer = connect_consumer()
sql = "INSERT INTO raw_events (source_file, payload) VALUES (%s, %s::jsonb)"
print("[worker] consuming")

with conn.cursor() as cursor:
    for message in consumer:
        value = message.value
        try:
            cursor.execute(sql, (value.get("filename", "unknown.json"), json.dumps(value)))
            print(f"[worker] stored {value.get('filename')}")
        except Exception as exc:
            print(f"[worker] failed to store: {exc}")
