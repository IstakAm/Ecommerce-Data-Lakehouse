
from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col, get_json_object, count
)

spark = (
    SparkSession.builder
    .appName("CompareSnapshotPayloads")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("ERROR")

original = spark.table(
    "lakehouse_catalog.bronze.cdc_events"
).alias("o")

recovery = spark.table(
    "lakehouse_catalog.bronze.cdc_events_recovery"
).alias("r")

keys = ["topic", "kafka_partition", "kafka_offset"]

joined = original.join(recovery, keys, "inner")

result = joined.select(
    *keys,
    get_json_object(
        col("o.kafka_value"), "$.payload.op"
    ).alias("original_op"),
    get_json_object(
        col("r.kafka_value"), "$.payload.op"
    ).alias("recovery_op"),
    get_json_object(
        col("o.kafka_value"), "$.payload.after"
    ).alias("original_after"),
    get_json_object(
        col("r.kafka_value"), "$.payload.after"
    ).alias("recovery_after"),
    get_json_object(
        col("o.kafka_value"), "$.payload.source.lsn"
    ).alias("original_lsn"),
    get_json_object(
        col("r.kafka_value"), "$.payload.source.lsn"
    ).alias("recovery_lsn")
)

print("\n========== SNAPSHOT PAYLOAD COMPARISON ==========")

print("Shared identities:", result.count())

print(
    "Different business after-images:",
    result.filter(
        ~col("original_after").eqNullSafe(
            col("recovery_after")
        )
    ).count()
)

print("\nSAMPLE RECORDS:")

result.select(
    "topic",
    "original_op",
    "recovery_op",
    "original_after",
    "recovery_after",
    "original_lsn",
    "recovery_lsn"
).show(10, truncate=100, vertical=True)

print("\n========== COMPARISON COMPLETE ==========")

spark.stop()
