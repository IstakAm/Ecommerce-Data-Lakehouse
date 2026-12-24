
from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col, get_json_object, regexp_extract
)

spark = (
    SparkSession.builder
    .appName("ComparePostgresBronze")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("ERROR")

df = spark.table(
    "lakehouse_catalog.bronze.cdc_events_recovery"
)

# Extract Debezium operation and source table.
events = (
    df.filter(col("kafka_value").isNotNull())
    .withColumn(
        "operation",
        get_json_object("kafka_value", "$.payload.op")
    )
    .withColumn(
        "source_table",
        regexp_extract("topic", r"[^.]+$", 0)
    )
)

# Count unique initial snapshot records.
snapshot = (
    events.filter(col("operation") == "r")
    .select(
        "source_table",
        "topic",
        "kafka_partition",
        "kafka_offset"
    )
    .dropDuplicates()
    .groupBy("source_table")
    .count()
    .orderBy("source_table")
)

print("\n========== BRONZE INITIAL SNAPSHOT ==========")
snapshot.show(20, truncate=False)

print("\n========== SNAPSHOT TOTAL ==========")
print(snapshot.agg({"count": "sum"}).first()[0])

spark.stop()
