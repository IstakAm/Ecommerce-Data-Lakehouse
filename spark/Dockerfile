
ARG SPARK_VERSION=4.1.4
FROM apache/spark:${SPARK_VERSION}

# Build-time versions
ARG SPARK_VERSION
ARG ICEBERG_VERSION=1.12.0
ARG KAFKA_CLIENTS_VERSION=3.9.1
ARG COMMONS_POOL2_VERSION=2.13.1

USER root

# Install download tools and add all required runtime dependencies.
RUN set -eux; \
    apt-get update; \
    apt-get install -y --no-install-recommends curl ca-certificates; \
    \
    curl -fL --retry 3 --retry-all-errors \
      "https://repo.maven.apache.org/maven2/org/apache/iceberg/iceberg-spark-runtime-4.1_2.13/${ICEBERG_VERSION}/iceberg-spark-runtime-4.1_2.13-${ICEBERG_VERSION}.jar" \
      -o /opt/spark/jars/iceberg-spark-runtime-4.1_2.13-${ICEBERG_VERSION}.jar; \
    \
    curl -fL --retry 3 --retry-all-errors \
      "https://repo.maven.apache.org/maven2/org/apache/iceberg/iceberg-aws-bundle/${ICEBERG_VERSION}/iceberg-aws-bundle-${ICEBERG_VERSION}.jar" \
      -o /opt/spark/jars/iceberg-aws-bundle-${ICEBERG_VERSION}.jar; \
    \
    curl -fL --retry 3 --retry-all-errors \
      "https://repo.maven.apache.org/maven2/org/apache/spark/spark-sql-kafka-0-10_2.13/${SPARK_VERSION}/spark-sql-kafka-0-10_2.13-${SPARK_VERSION}.jar" \
      -o /opt/spark/jars/spark-sql-kafka-0-10_2.13-${SPARK_VERSION}.jar; \
    \
    curl -fL --retry 3 --retry-all-errors \
      "https://repo.maven.apache.org/maven2/org/apache/spark/spark-token-provider-kafka-0-10_2.13/${SPARK_VERSION}/spark-token-provider-kafka-0-10_2.13-${SPARK_VERSION}.jar" \
      -o /opt/spark/jars/spark-token-provider-kafka-0-10_2.13-${SPARK_VERSION}.jar; \
    \
    curl -fL --retry 3 --retry-all-errors \
      "https://repo.maven.apache.org/maven2/org/apache/kafka/kafka-clients/${KAFKA_CLIENTS_VERSION}/kafka-clients-${KAFKA_CLIENTS_VERSION}.jar" \
      -o /opt/spark/jars/kafka-clients-${KAFKA_CLIENTS_VERSION}.jar; \
    \
    curl -fL --retry 3 --retry-all-errors \
      "https://repo.maven.apache.org/maven2/org/apache/commons/commons-pool2/${COMMONS_POOL2_VERSION}/commons-pool2-${COMMONS_POOL2_VERSION}.jar" \
      -o /opt/spark/jars/commons-pool2-${COMMONS_POOL2_VERSION}.jar; \
    \
    rm -rf /var/lib/apt/lists/*

USER spark
