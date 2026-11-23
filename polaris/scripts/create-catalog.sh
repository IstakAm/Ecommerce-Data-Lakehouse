#!/usr/bin/env bash
set -euo pipefail

source .env

POLARIS_URL="http://localhost:8181"
CATALOG_NAME="lakehouse_catalog"

# Obtain an access token.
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

# Avoid creating the catalog twice.
STATUS=$(curl -s -o /dev/null -w "%{http_code}" \
  "$POLARIS_URL/api/management/v1/catalogs/$CATALOG_NAME" \
  -H "Authorization: Bearer $TOKEN")

if [[ "$STATUS" == "200" ]]; then
  echo "Catalog $CATALOG_NAME already exists."
  exit 0
fi

if [[ "$STATUS" != "404" ]]; then
  echo "Unexpected catalog lookup status: $STATUS"
  exit 1
fi

curl -fsS -X POST \
  "$POLARIS_URL/api/management/v1/catalogs" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "catalog": {
      "name": "lakehouse_catalog",
      "type": "INTERNAL",
      "properties": {
        "default-base-location": "s3://lakehouse/warehouse"
      },
      "storageConfigInfo": {
        "storageType": "S3",
        "endpoint": "http://minio:9000",
        "pathStyleAccess": true,
        "stsUnavailable": true,
        "region": "us-east-1"
      }
    }
  }'

echo
echo "Catalog $CATALOG_NAME created."
