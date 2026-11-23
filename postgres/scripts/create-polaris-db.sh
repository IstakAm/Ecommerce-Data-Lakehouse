#!/usr/bin/env bash
set -euo pipefail

source .env

docker compose exec -T postgres \
  psql -U "$POSTGRES_USER" -d postgres \
  -v db="$POLARIS_DB" \
  -v db_user="$POLARIS_DB_USER" \
  -v db_password="$POLARIS_DB_PASSWORD" <<'SQL'

SELECT format('CREATE ROLE %I LOGIN PASSWORD %L', :'db_user', :'db_password')
WHERE NOT EXISTS (
    SELECT FROM pg_roles WHERE rolname = :'db_user'
)
\gexec

SELECT format('CREATE DATABASE %I OWNER %I', :'db', :'db_user')
WHERE NOT EXISTS (
    SELECT FROM pg_database WHERE datname = :'db'
)
\gexec

SQL

echo "Polaris database is ready."
