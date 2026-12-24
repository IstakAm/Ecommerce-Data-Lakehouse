from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("CountUniqueBronzeEvents")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("ERROR")

original = spark.table(
    "lakehouse_catalog.bronze.cdc_events"
)

recovery = spark.table(
    "lakehouse_catalog.bronze.cdc_events_recovery"
)

combined = original.unionByName(recovery)

identity = [
    "topic",
    "kafka_partition",
    "kafka_offset",
    "kafka_timestamp",
    "kafka_key",
    "kafka_value"
]

print("\n========== EVENT IDENTITY REPORT ==========")

print("Original records:", original.count())
print("Recovery records:", recovery.count())
print("Combined records:", combined.count())

unique = combined.dropDuplicates(identity)

print("Unique complete events:", unique.count())
print("Exact duplicate copies:", combined.count() - unique.count())

print("\nEVENTS BY SOURCE:")
unique.groupBy("topic").count().orderBy("topic").show(
    20, truncate=False
)

print("========== REPORT COMPLETE ==========")

spark.stop()
