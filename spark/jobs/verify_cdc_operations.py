
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, get_json_object

spark = (
    SparkSession.builder
    .appName("VerifyCDCOperations")
    .getOrCreate()
)

df = spark.table(
    "lakehouse_catalog.bronze.cdc_events_recovery"
)

events = (
    df.filter(
        col("topic") == "ecommerce.public.users"
    )
    .withColumn(
        "operation",
        get_json_object(col("kafka_value"), "$.payload.op")
    )
    .withColumn(
        "username",
        get_json_object(col("kafka_value"), "$.payload.after.username")
    )
    .withColumn(
        "before_username",
        get_json_object(col("kafka_value"), "$.payload.before.username")
    )
)

print("\n=== TEST USER EVENTS ===")

events.filter(
    (col("username") == "bronze_cdc_test_7f3a91") |
    (col("before_username") == "bronze_cdc_test_7f3a91")
).select(
    "operation",
    "username",
    "before_username",
    "kafka_offset",
    "kafka_timestamp"
).orderBy("kafka_offset").show(20, truncate=False)

print("\n=== CDC OPERATION COUNTS ===")

events.groupBy("operation").count().show()

spark.stop()
