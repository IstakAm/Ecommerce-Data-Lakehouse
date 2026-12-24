from pyspark.sql import SparkSession
from pyspark.sql.functions import col

spark = (
    SparkSession.builder
    .appName("InspectNullEvents")
    .getOrCreate()
)

df = spark.table(
    "lakehouse_catalog.bronze.cdc_events_recovery"
)

df.filter(
    col("kafka_value").isNull()
).select(
    "topic",
    "kafka_partition",
    "kafka_offset",
    "kafka_key",
    "kafka_timestamp"
).show(20, truncate=False)

spark.stop()
