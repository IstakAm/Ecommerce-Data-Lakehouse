#!/usr/bin/env bash
set -euo pipefail

source .env

POLARIS_URL="http://localhost:8181"
CATALOG_NAME="lakehouse_catalog"

TOKEN=$(
  curl -fsS -X POST \
    "$POLARIS_URL/api/catalog/v1/oauth/tokens" \
    -H "Content-Type: application/x-www-form-urlencoded" \
    --data-urlencode "grant_type=client_credentials" \
    --data-urlencode "client_id=$POLARIS_CLIENT_ID" \
    --data-urlencode "client_secret=$POLARIS_CLIENT_SECRET" \
    --data-urlencode "scope=PRINCIPAL_ROLE:ALL" |
  python3 -c 'import json,sys; print(json.load(sys.stdin)["access_token"])'
)

for namespace in bronze silver gold; do
  STATUS=$(curl -s -o /dev/null -w "%{http_code}" \
    "$POLARIS_URL/api/catalog/v1/$CATALOG_NAME/namespaces/$namespace" \
    -H "Authorization: Bearer $TOKEN")

  if [[ "$STATUS" == "200" ]]; then
    echo "$namespace already exists."
    continue
  fi

  if [[ "$STATUS" != "404" ]]; then
    echo "Unexpected status $STATUS for $namespace"
    exit 1
  fi

  curl -fsS -X POST \
    "$POLARIS_URL/api/catalog/v1/$CATALOG_NAME/namespaces" \
    -H "Authorization: Bearer $TOKEN" \
    -H "Content-Type: application/json" \
    -d "{\"namespace\":[\"$namespace\"]}"

  echo "Created namespace: $namespace"
done
