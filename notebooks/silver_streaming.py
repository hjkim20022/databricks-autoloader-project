from pyspark.sql.functions import col


def prepare_silver(bronze_df):
    return (
        bronze_df.where(col("quantity").isNotNull())
        .withColumn("revenue", col("quantity") * col("unit_price"))
    )


if __name__ == "__main__":
    bronze_df = spark.read.table("autoloader_catalog.retail_streaming.bronze_retail_sales")
    silver_df = prepare_silver(bronze_df)
    silver_df.write.mode("overwrite").saveAsTable(
        "autoloader_catalog.retail_streaming.silver_retail_sales"
    )
    display(silver_df)
