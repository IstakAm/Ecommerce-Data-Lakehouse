#!/usr/bin/env bash
set -euo pipefail

source .env

docker compose exec minio mc alias set local \
    http://localhost:9000 \
    "$MINIO_ROOT_USER" \
    "$MINIO_ROOT_PASSWORD"

docker compose exec minio mc mb --ignore-existing local/lakehouse

echo "Bucket lakehouse is ready."
