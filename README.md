# Incremental retail sales ingestion with Databricks Auto Loader

**HeeJung Kim** · Databricks Auto Loader · PySpark · Delta Lake

Retail sales files arrive in batches. This project uses Auto Loader to append new files to a Bronze Delta table. Silver calculates line revenue for rows with a quantity, and Gold groups those rows by product category.

## Follow a transaction

Order **1002** contains two mice at **25.50** each. Its Silver revenue is **51.00**. Order **1011** arrives with a unit price of 700 and an empty quantity. Bronze retains it for investigation. Silver excludes it before calculating revenue, so it contributes nothing to the Gold category total.

[Valid sample](data/retail_sales_01.csv) · [Missing-quantity sample](data/retail_sales_bad.csv) · [Silver transformation](notebooks/silver_streaming.py) · [Regression tests](tests/test_revenue_calculation.py)

| Stage | Implementation |
|---|---|
| Bronze | [Auto Loader](notebooks/bronze_streaming.py) reads arriving CSVs with an available-now streaming trigger. Schema and checkpoint locations track ingestion across runs. |
| Silver | A batch read of Bronze filters null quantities, computes quantity × unit price and replaces the Silver table. |
| Gold | A [batch aggregation](notebooks/gold_streaming.py) groups Silver revenue by category and replaces the Gold summary. |

## Check the result

The tests run the same Silver function used by the notebook with local Spark. With the first sales file and the missing-quantity sample, five valid rows remain and their revenue totals **1,996.00**. The GitHub Actions workflow runs the tests for pull requests and pushes to main.

```bash
python -m pip install pyspark==3.5.3 pytest==8.3.5
python -m pytest -q
```

Use Python 3.11 and Java 17 for the environment used by CI. In Databricks, run the Bronze, Silver and Gold scripts in order against the `autoloader_catalog.retail_streaming` schema.

## Databricks execution evidence

[Incremental file ingestion](screenshots/05_incremental_ingestion.png) · [Workflow execution](screenshots/04_workflow_success.png) · [Quantity check](screenshots/06_data_quality_validation.png) · [Gold category totals](screenshots/07_gold_after_data_quality.png) · [New discount column in Bronze](screenshots/10_schema_evolution_discount.png) · [CI runs](https://github.com/hjkim20022/databricks-autoloader-project/actions/workflows/databricks-pipeline.yml)
