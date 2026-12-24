
from pyspark.sql import SparkSession
from pyspark.sql.functions import col

spark = (
    SparkSession.builder
    .appName("VerifyBronzeRecovery")
    .getOrCreate()
)

table = "lakehouse_catalog.bronze.cdc_events_recovery"

df = spark.table(table)

print("\n========== TOTAL EVENTS ==========")
print(df.count())

print("\n========== EVENTS BY TOPIC ==========")
df.groupBy("topic").count().orderBy("topic").show(
    50, truncate=False
)

print("\n========== CDC OPERATIONS ==========")

df.createOrReplaceTempView("events")

spark.sql("""
    SELECT
        regexp_extract(topic, '[^.]+$', 0) AS source_table,
        get_json_object(kafka_value, '$.payload.op') AS operation,
        COUNT(*) AS event_count
    FROM events
    GROUP BY 1, 2
    ORDER BY 1, 2
""").show(50, truncate=False)

print("\n========== DUPLICATE IDENTITIES ==========")

duplicates = (
    df.groupBy("topic", "kafka_partition", "kafka_offset")
    .count()
    .filter(col("count") > 1)
)

duplicates.show(20, truncate=False)

print("\n========== VERIFICATION COMPLETE ==========")

spark.stop()
