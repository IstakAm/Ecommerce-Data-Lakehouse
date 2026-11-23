#!/bin/sh
set -eu

: "${POLARIS_CLIENT_ID:?POLARIS_CLIENT_ID is required}"
: "${POLARIS_CLIENT_SECRET:?POLARIS_CLIENT_SECRET is required}"
: "${MINIO_ROOT_USER:?MINIO_ROOT_USER is required}"
: "${MINIO_ROOT_PASSWORD:?MINIO_ROOT_PASSWORD is required}"

exec /opt/spark/bin/spark-submit \
  --master 'local[2]' \
  --conf spark.driver.memory=1g \
  --conf spark.sql.extensions=org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions \
  --conf spark.sql.catalog.lakehouse_catalog=org.apache.iceberg.spark.SparkCatalog \
  --conf spark.sql.catalog.lakehouse_catalog.type=rest \
  --conf spark.sql.catalog.lakehouse_catalog.uri=http://polaris:8181/api/catalog \
  --conf spark.sql.catalog.lakehouse_catalog.warehouse=lakehouse_catalog \
  --conf spark.sql.catalog.lakehouse_catalog.rest.auth.type=oauth2 \
  --conf "spark.sql.catalog.lakehouse_catalog.credential=${POLARIS_CLIENT_ID}:${POLARIS_CLIENT_SECRET}" \
  --conf spark.sql.catalog.lakehouse_catalog.oauth2-server-uri=http://polaris:8181/api/catalog/v1/oauth/tokens \
  --conf spark.sql.catalog.lakehouse_catalog.scope=PRINCIPAL_ROLE:ALL \
  --conf spark.sql.catalog.lakehouse_catalog.token-refresh-enabled=true \
  --conf spark.sql.catalog.lakehouse_catalog.io-impl=org.apache.iceberg.aws.s3.S3FileIO \
  --conf spark.sql.catalog.lakehouse_catalog.s3.endpoint=http://minio:9000 \
  --conf spark.sql.catalog.lakehouse_catalog.s3.path-style-access=true \
  --conf "spark.sql.catalog.lakehouse_catalog.s3.access-key-id=${MINIO_ROOT_USER}" \
  --conf "spark.sql.catalog.lakehouse_catalog.s3.secret-access-key=${MINIO_ROOT_PASSWORD}" \
  --conf spark.sql.catalog.lakehouse_catalog.client.region=us-east-1 \
  --conf 'spark.redaction.regex=(?i)secret|password|token|access[.]?key|credential' \
  "$@"
