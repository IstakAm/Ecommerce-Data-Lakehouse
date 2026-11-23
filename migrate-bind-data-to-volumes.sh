#!/usr/bin/env bash
set -euo pipefail

# Run from the repository root after installing the new Compose file
# and stopping the old stack with: docker compose down

volume_name() {
  docker compose config --format json |
    python3 -c 'import json,sys; d=json.load(sys.stdin); print(d["volumes"][sys.argv[1]]["name"])' "$1"
}

copy_dir_to_volume() {
  local key="$1"
  local source="$2"
  local target

  [[ -d "$source" ]] || { echo "Missing source directory: $source" >&2; exit 1; }
  target="$(volume_name "$key")"

  if docker volume inspect "$target" >/dev/null 2>&1; then
    echo "Refusing to overwrite existing Docker volume: $target" >&2
    exit 1
  fi

  echo "Copying $source -> $target"
  docker volume create "$target" >/dev/null
  docker run --rm --user 0:0 \
    -v "$PWD/$source:/source:ro" \
    -v "$target:/destination" \
    alpine:3.21 \
    sh -c 'cp -a /source/. /destination/'
}

copy_dir_to_volume postgres_data      data/postgres
copy_dir_to_volume kafka_data         data/kafka
copy_dir_to_volume minio_data         data/minio
copy_dir_to_volume keeper_data        data/keeper
copy_dir_to_volume clickhouse_01_data data/clickhouse-01
copy_dir_to_volume clickhouse_02_data data/clickhouse-02

echo
echo "Copy complete. Do not delete the old ./data directories until the stack is verified."
