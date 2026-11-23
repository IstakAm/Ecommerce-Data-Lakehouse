from pyspark.sql import SparkSession
from pyspark.sql.functions import col, current_timestamp

spark = (
    SparkSession.builder
    .appName("KafkaToBronze")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("WARN")

# Create the Bronze event-history table if it doesn't exist.
spark.sql("""
    CREATE TABLE IF NOT EXISTS
    lakehouse_catalog.bronze.cdc_events (
        topic STRING,
        kafka_partition INT,
        kafka_offset BIGINT,
        kafka_timestamp TIMESTAMP,
        kafka_key STRING,
        kafka_value STRING,
        ingested_at TIMESTAMP
    )
    USING iceberg
""")

# Subscribe to all six Debezium topics.
kafka_stream = (
    spark.readStream
    .format("kafka")
    .option("kafka.bootstrap.servers", "kafka:9093")
    .option(
        "subscribePattern",
        r"ecommerce\.public\.(users|brands|categories|products|orders|order_items)"
    )
    .option("startingOffsets", "earliest")
    .option("maxOffsetsPerTrigger", "1000")
    .load()
)

# Preserve the original Kafka event and its source metadata.
bronze_events = kafka_stream.select(
    col("topic"),
    col("partition").cast("int").alias("kafka_partition"),
    col("offset").cast("long").alias("kafka_offset"),
    col("timestamp").alias("kafka_timestamp"),
    col("key").cast("string").alias("kafka_key"),
    col("value").cast("string").alias("kafka_value"),
    current_timestamp().alias("ingested_at")
)

query = (
    bronze_events.writeStream
    .format("iceberg")
    .outputMode("append")
    .option(
        "checkpointLocation",
        "/opt/spark/checkpoints/bronze-cdc"
    )
    .trigger(processingTime="10 seconds")
    .toTable("lakehouse_catalog.bronze.cdc_events")
)

query.awaitTermination()
