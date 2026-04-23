# Advanced Docker Compose Lab

## Stack
- Kafka + Zookeeper + Kafdrop
- PostgreSQL
- Python Monitor, Worker, API and Client

## Flow
1. `monitor` watches `./data/input`
2. new JSON files are published to Kafka topic `raw-data`
3. `worker` stores the messages into PostgreSQL
4. `api` rebroadcasts the messages over WebSocket
5. `client` prints the messages

## Networks
- `backend_net`: Kafka, Zookeeper, Kafdrop, PostgreSQL, Monitor, Worker, API
- `frontend_net`: API, Client

The Worker is the only service talking directly to PostgreSQL.

## Quick start
```bash
cp .env.example .env
docker compose up -d --build
docker compose ps
```

## Test the flow
Watch the client:
```bash
docker compose logs -f client
```

Create a new file:
```bash
cat > data/input/event-02.json <<'EOF'
{
  "device_id": "sensor-02",
  "temperature": 31.1,
  "humidity": 58,
  "status": "warning"
}
EOF
```

## Validate storage
```bash
docker compose exec postgres psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "SELECT id, source_file, payload, created_at FROM raw_events ORDER BY id DESC LIMIT 5;"
```

## Backup before risky changes
```bash
chmod +x backup_manager.sh
./backup_manager.sh backup
./backup_manager.sh list
```

## Restore after a failed worker deploy
```bash
./backup_manager.sh restore ./backups/pgdump_streamdb_YYYYMMDD_HHMMSS.sql
```

Do not use `docker compose down -v` in an emergency rollback, or the PostgreSQL volume will be removed.
