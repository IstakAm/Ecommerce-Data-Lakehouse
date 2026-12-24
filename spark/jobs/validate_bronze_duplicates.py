
from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col, count, countDistinct
)

spark = (
    SparkSession.builder
    .appName("ValidateBronzeDuplicates")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("ERROR")

tables = [
    "lakehouse_catalog.bronze.cdc_events",
    "lakehouse_catalog.bronze.cdc_events_recovery"
]

keys = ["topic", "kafka_partition", "kafka_offset"]

print("\n========== DUPLICATE VALIDATION ==========")

for table in tables:
    df = spark.table(table)

    grouped = df.groupBy(*keys).agg(
        count("*").alias("copies"),
        countDistinct("kafka_key", "kafka_value").alias("payload_versions")
    )

    duplicates = grouped.filter(col("copies") > 1)
    conflicts = grouped.filter(col("payload_versions") > 1)

    print(f"\nTABLE: {table}")
    print("Physical records:", df.count())
    print("Unique identities:", df.select(*keys).distinct().count())
    print("Duplicated identities:", duplicates.count())
    print("Conflicting payload identities:", conflicts.count())

    if conflicts.count() > 0:
        print("CONFLICTS FOUND:")
        conflicts.show(10, truncate=False)

print("\n========== VALIDATION COMPLETE ==========")

spark.stop()
