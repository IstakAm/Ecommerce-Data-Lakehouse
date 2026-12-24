
from pyspark.sql import SparkSession
from pyspark.sql.functions import col

spark = (
    SparkSession.builder
    .appName("CompareBronzeCopies")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("ERROR")

original = spark.table(
    "lakehouse_catalog.bronze.cdc_events"
).dropDuplicates([
    "topic", "kafka_partition", "kafka_offset"
]).alias("o")

recovery = spark.table(
    "lakehouse_catalog.bronze.cdc_events_recovery"
).dropDuplicates([
    "topic", "kafka_partition", "kafka_offset"
]).alias("r")

keys = ["topic", "kafka_partition", "kafka_offset"]

joined = original.join(
    recovery,
    keys,
    "inner"
)

print("\n========== CROSS-TABLE COMPARISON ==========")
print("Shared identities:", joined.count())

checks = {
    "kafka_timestamp": ~col("o.kafka_timestamp").eqNullSafe(
        col("r.kafka_timestamp")
    ),
    "kafka_key": ~col("o.kafka_key").eqNullSafe(
        col("r.kafka_key")
    ),
    "kafka_value": ~col("o.kafka_value").eqNullSafe(
        col("r.kafka_value")
    )
}

for field, condition in checks.items():
    count = joined.filter(condition).count()
    print(f"{field} differences: {count}")

print("\n========== DIFFERING RECORDS ==========")

condition = (
    checks["kafka_timestamp"] |
    checks["kafka_key"] |
    checks["kafka_value"]
)

joined.filter(condition).select(
    *keys,
    col("o.kafka_timestamp").alias("original_timestamp"),
    col("r.kafka_timestamp").alias("recovery_timestamp"),
    col("o.kafka_key").alias("original_key"),
    col("r.kafka_key").alias("recovery_key"),
    col("o.kafka_value").alias("original_value"),
    col("r.kafka_value").alias("recovery_value")
).show(20, truncate=100, vertical=True)

print("\n========== COMPARISON COMPLETE ==========")

spark.stop()
