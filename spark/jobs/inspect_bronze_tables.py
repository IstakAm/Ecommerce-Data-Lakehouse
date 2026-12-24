
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, count, countDistinct

spark = (
    SparkSession.builder
    .appName("InspectBronzeTables")
    .getOrCreate()
)

original = spark.table(
    "lakehouse_catalog.bronze.cdc_events"
)

recovery = spark.table(
    "lakehouse_catalog.bronze.cdc_events_recovery"
)

identity = ["topic", "kafka_partition", "kafka_offset"]

print("\n========== ORIGINAL BRONZE ==========")
print("Records:", original.count())

original.groupBy("topic").count().orderBy("topic").show(
    20, truncate=False
)

print("\n========== RECOVERY BRONZE ==========")
print("Records:", recovery.count())

recovery.groupBy("topic").count().orderBy("topic").show(
    20, truncate=False
)

print("\n========== DUPLICATES IN ORIGINAL ==========")

original.groupBy(*identity).count().filter(
    col("count") > 1
).show(20, truncate=False)

print("\n========== DUPLICATES IN RECOVERY ==========")

recovery.groupBy(*identity).count().filter(
    col("count") > 1
).show(20, truncate=False)

print("\n========== OVERLAP BETWEEN TABLES ==========")

original_keys = original.select(*identity).distinct()
recovery_keys = recovery.select(*identity).distinct()

overlap = original_keys.join(
    recovery_keys,
    identity,
    "inner"
)

print("Shared event identities:", overlap.count())

print("\n========== DISTINCT EVENT TOTAL ==========")

combined = original.unionByName(recovery)

distinct_events = combined.dropDuplicates(identity)

print("Combined physical records:", combined.count())
print("Unique Kafka events:", distinct_events.count())

print("\n========== CONSOLIDATION INSPECTION COMPLETE ==========")

spark.stop()
