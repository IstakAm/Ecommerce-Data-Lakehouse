#!/usr/bin/env bash
set -euo pipefail

set -a
source .env
set +a

: "${DEBEZIUM_PASSWORD:?DEBEZIUM_PASSWORD is required}"

CONFIG_FILE="debezium/connectors/postgres-connector.json"
TEMP_CONFIG="$(mktemp)"
trap 'rm -f "$TEMP_CONFIG"' EXIT

chmod 600 "$TEMP_CONFIG"

python3 - "$CONFIG_FILE" "$TEMP_CONFIG" <<'PY'
import json
import os
import sys

template_path, output_path = sys.argv[1:3]

with open(template_path) as f:
    payload = json.load(f)

payload["config"]["database.password"] = os.environ["DEBEZIUM_PASSWORD"]

with open(output_path, "w") as f:
    json.dump(payload, f)
PY

curl --fail --show-error \
  -X POST http://localhost:8083/connectors \
  -H "Content-Type: application/json" \
  --data @"$TEMP_CONFIG"

echo
