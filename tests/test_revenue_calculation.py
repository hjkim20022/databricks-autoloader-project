from decimal import Decimal
from pathlib import Path

import pytest
from pyspark.sql import SparkSession

from notebooks.silver_streaming import prepare_silver


@pytest.fixture(scope="module")
def bronze_sales():
    spark = (
        SparkSession.builder.master("local[1]")
        .appName("retail-silver-tests")
        .config("spark.ui.enabled", "false")
        .getOrCreate()
    )
    data = Path(__file__).resolve().parents[1] / "data"
    schema = (
        "order_id LONG, order_date DATE, customer_id STRING, product STRING, "
        "category STRING, quantity INT, unit_price DECIMAL(12, 2)"
    )
    try:
        yield spark.read.option("header", True).schema(schema).csv([
            str(data / "retail_sales_01.csv"),
            str(data / "retail_sales_bad.csv"),
        ])
    finally:
        spark.stop()


def test_missing_quantity_stays_in_bronze_and_is_excluded_from_silver(bronze_sales):
    bad_order = bronze_sales.where("order_id = 1011").first()
    assert bad_order.quantity is None
    silver = prepare_silver(bronze_sales)
    assert silver.where("order_id = 1011").count() == 0
    assert silver.count() == 5


def test_revenue_uses_quantity_and_decimal_unit_price(bronze_sales):
    silver = prepare_silver(bronze_sales)
    revenues = {row.order_id: row.revenue for row in silver.select("order_id", "revenue").collect()}
    assert revenues[1001] == Decimal("1200.00")
    assert revenues[1002] == Decimal("51.00")
    assert sum(revenues.values()) == Decimal("1996.00")
