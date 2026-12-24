
from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col, count, countDistinct, struct
)

spark = (
    SparkSession.builder
    .appName("InspectBronzeConflicts")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("ERROR")

tables = [
    "lakehouse_catalog.bronze.cdc_events",
    "lakehouse_catalog.bronze.cdc_events_recovery"
]

keys = ["topic", "kafka_partition", "kafka_offset"]

for table in tables:
    df = spark.table(table)

    # Compare source event fields, including nullable values.
    payload = struct(
        col("kafka_timestamp"),
        col("kafka_key"),
        col("kafka_value")
    )

    grouped = df.groupBy(*keys).agg(
        count("*").alias("copies"),
        countDistinct(payload).alias("versions")
    )

    conflicts = grouped.filter(col("versions") > 1)

    print(f"\n========== {table} ==========")
    print("Conflicting identities:", conflicts.count())

    if conflicts.count() > 0:
        details = df.join(
            conflicts.select(*keys),
            keys,
            "inner"
        )

        details.select(
            *keys,
            "kafka_timestamp",
            "kafka_key",
            "kafka_value"
        ).orderBy(
            *keys
        ).show(30, truncate=80, vertical=True)

spark.stop()
