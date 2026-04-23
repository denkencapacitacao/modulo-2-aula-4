#!/usr/bin/env bash
set -euo pipefail

COMPOSE_CMD="docker compose"
BACKUP_DIR="${BACKUP_DIR:-./backups}"
TIMESTAMP="$(date +%Y%m%d_%H%M%S)"
ENV_FILE=".env"

if [[ -f "$ENV_FILE" ]]; then
  set -a
  source "$ENV_FILE"
  set +a
fi

POSTGRES_DB="${POSTGRES_DB:-streamdb}"
POSTGRES_USER="${POSTGRES_USER:-streamuser}"

mkdir -p "$BACKUP_DIR"

backup() {
  local file="$BACKUP_DIR/pgdump_${POSTGRES_DB}_${TIMESTAMP}.sql"
  echo "[backup] creating $file"
  $COMPOSE_CMD exec -T postgres pg_dump -U "$POSTGRES_USER" "$POSTGRES_DB" > "$file"
  echo "[backup] done"
}

restore() {
  local file="${1:-}"
  if [[ -z "$file" || ! -f "$file" ]]; then
    echo "usage: $0 restore <backup-file.sql>"
    exit 1
  fi
  echo "[restore] restoring from $file"
  cat "$file" | $COMPOSE_CMD exec -T postgres psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"
  echo "[restore] done"
}

list_backups() {
  ls -1 "$BACKUP_DIR" || true
}

case "${1:-}" in
  backup) backup ;;
  restore) restore "${2:-}" ;;
  list) list_backups ;;
  *) echo "usage: $0 {backup|restore <file>|list}"; exit 1 ;;
esac
