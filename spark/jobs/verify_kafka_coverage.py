
from pyspark.sql import SparkSession
from pyspark.sql.functions import col

spark = (
    SparkSession.builder
    .appName("VerifyKafkaCoverage")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("ERROR")

# Read all currently retained Kafka records.
kafka = (
    spark.read
    .format("kafka")
    .option("kafka.bootstrap.servers", "kafka:9093")
    .option(
        "subscribePattern",
        r"ecommerce\.public\.(users|brands|categories|products|orders|order_items)"
    )
    .option("startingOffsets", "earliest")
    .option("endingOffsets", "latest")
    .load()
    .select(
        col("topic"),
        col("partition").cast("int").alias("kafka_partition"),
        col("offset").cast("long").alias("kafka_offset"),
        col("timestamp").alias("kafka_timestamp"),
        col("key").cast("string").alias("kafka_key"),
        col("value").cast("string").alias("kafka_value")
    )
)

bronze = spark.table(
    "lakehouse_catalog.bronze.cdc_events_consolidated"
).select(
    "topic",
    "kafka_partition",
    "kafka_offset",
    "kafka_timestamp",
    "kafka_key",
    "kafka_value"
)

identity = [
    "topic",
    "kafka_partition",
    "kafka_offset",
    "kafka_timestamp",
    "kafka_key",
    "kafka_value"
]

missing = kafka.exceptAll(bronze.select(*identity))

print("\n========== KAFKA COVERAGE REPORT ==========")

print("Kafka records:", kafka.count())
print("Consolidated Bronze records:", bronze.count())
print("Kafka records missing from Bronze:", missing.count())

print("\nMISSING RECORDS:")

missing.select(
    "topic",
    "kafka_partition",
    "kafka_offset"
).show(20, truncate=False)

if missing.count() == 0:
    print("RESULT: ALL KAFKA RECORDS ARE REPRESENTED IN BRONZE")
else:
    print("RESULT: COVERAGE INCOMPLETE")

print("\n========== REPORT COMPLETE ==========")

spark.stop()
