from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col, get_json_object, count
)

spark = (
    SparkSession.builder
    .appName("VerifyConsolidatedBronze")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("ERROR")

df = spark.table(
    "lakehouse_catalog.bronze.cdc_events_consolidated"
)

events = (
    df.withColumn(
        "operation",
        get_json_object("kafka_value", "$.payload.op")
    )
)

print("\n========== CONSOLIDATED BRONZE ==========")

print("Total events:", df.count())
print("NULL Kafka values:", df.filter(col("kafka_value").isNull()).count())

print("\nEVENTS BY SOURCE:")
df.groupBy("topic").count().orderBy("topic").show(
    20, truncate=False
)

print("\nEVENTS BY OPERATION:")
events.groupBy("operation").count().orderBy("operation").show(
    20, truncate=False
)

print("\n========== VERIFICATION COMPLETE ==========")

spark.stop()
