from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("IcebergConnectionTest")
    .getOrCreate()
)

spark.sql("""
    CREATE OR REPLACE TABLE
    lakehouse_catalog.bronze.spark_smoke_test
    USING iceberg
    AS
    SELECT
        CAST(1 AS BIGINT) AS id,
        'Spark and Iceberg are working!' AS message
""")

print("Reading the Iceberg table:")

spark.sql("""
    SELECT * FROM lakehouse_catalog.bronze.spark_smoke_test
""").show(truncate=False)

spark.stop()
