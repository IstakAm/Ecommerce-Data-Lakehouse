
from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("ConsolidateBronze")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("ERROR")

original = spark.table(
    "lakehouse_catalog.bronze.cdc_events"
)

recovery = spark.table(
    "lakehouse_catalog.bronze.cdc_events_recovery"
)

identity = [
    "topic",
    "kafka_partition",
    "kafka_offset",
    "kafka_timestamp",
    "kafka_key",
    "kafka_value"
]

print("\n========== BRONZE CONSOLIDATION ==========")

combined = original.unionByName(recovery)

physical_count = combined.count()

# Preserve every distinct complete Kafka event.
consolidated = combined.dropDuplicates(identity)

unique_count = consolidated.count()

print(f"Physical records: {physical_count}")
print(f"Unique events: {unique_count}")
print(f"Duplicate copies: {physical_count - unique_count}")

if physical_count != 115 or unique_count != 78:
    raise RuntimeError("Unexpected event counts. Aborting.")

target = "lakehouse_catalog.bronze.cdc_events_consolidated"

# Write to a separate Iceberg table.
consolidated.writeTo(target).createOrReplace()

# Verify committed data.
result = spark.table(target)

final_count = result.count()

if final_count != unique_count:
    raise RuntimeError("Consolidated record count mismatch.")

# Verify there are no exact duplicate event identities.
duplicates = (
    result.groupBy(*identity)
    .count()
    .filter("count > 1")
    .count()
)

if duplicates != 0:
    raise RuntimeError("Duplicate events found after consolidation.")

print(f"Committed records: {final_count}")
print(f"Remaining duplicates: {duplicates}")
print("RESULT: SUCCESS")
print(f"CANONICAL CANDIDATE: {target}")

spark.stop()
