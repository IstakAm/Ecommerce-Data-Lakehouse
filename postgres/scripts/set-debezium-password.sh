#!/usr/bin/env bash
set -euo pipefail

set -a
source .env
set +a

: "${DEBEZIUM_PASSWORD:?DEBEZIUM_PASSWORD is required}"
: "${POSTGRES_USER:?POSTGRES_USER is required}"
: "${POSTGRES_DB:?POSTGRES_DB is required}"

docker compose exec -T postgres \
  psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" \
  -c "ALTER ROLE debezium PASSWORD '$DEBEZIUM_PASSWORD';"
