
from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("CheckBronze")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("ERROR")

try:
    result = spark.sql("""
        SELECT
            kafka_value
        FROM lakehouse_catalog.bronze.cdc_events
        WHERE kafka_value LIKE '%bronze_test_2%'
        LIMIT 5
    """)

    rows = result.collect()

    if rows:
        print("\nSUCCESS: Record found in Bronze!")
        for row in rows:
            print(row.kafka_value)
    else:
        print("\nNOT FOUND: Record has not arrived in Bronze yet.")

finally:
    spark.stop()
