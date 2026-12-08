# Databricks notebook source
# MAGIC %md
# MAGIC # DQ Framework demo: bronze to silver
# MAGIC Upload the `dq_framework/` folder next to this notebook (or to a Repo) and update the paths below.

# COMMAND ----------

import sys

FRAMEWORK_ROOT = "/Workspace/Repos/DQ Framework"   # folder that CONTAINS dq_framework/
CONFIG_PATH = f"{FRAMEWORK_ROOT}/dq_framework/configs/customers_bronze_to_silver.yaml"
sys.path.insert(0, FRAMEWORK_ROOT)

CATALOG, SCHEMA = "main", "dq_demo"          # change to a catalog/schema you can write to
BRONZE = f"{CATALOG}.{SCHEMA}.customers_bronze"
SILVER = f"{CATALOG}.{SCHEMA}.customers_silver"
QUARANTINE = f"{CATALOG}.{SCHEMA}.customers_quarantine"
METRICS = f"{CATALOG}.{SCHEMA}.dq_results"

spark.sql(f"CREATE SCHEMA IF NOT EXISTS {CATALOG}.{SCHEMA}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Load sample data into bronze (all columns as strings, like raw ingestion)

# COMMAND ----------

csv_path = "/Volumes/<catalog>/<schema>/<volume>/customers.csv"   # upload customers.csv here first

(spark.read.option("header", True).csv(csv_path)
    .write.format("delta").mode("overwrite").saveAsTable(BRONZE))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Batch: bronze to silver

# COMMAND ----------

from dq_framework.config_loader import load_config
from dq_framework.pipeline import process_batch

config = load_config(CONFIG_PATH)
result = process_batch(spark.table(BRONZE), config, SILVER, QUARANTINE, METRICS)

print("gate:", result.gate_status, "| total:", result.total_rows, "| quarantined:", result.invalid_rows)

# COMMAND ----------

display(spark.table(QUARANTINE).select("customer_id", "name", "email", "age", "_dq_failed_rules"))

# COMMAND ----------

display(spark.table(METRICS).orderBy("checked_at", "rule_name"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Streaming: same config, same engine
# MAGIC Run this instead of the batch cell to validate a stream micro-batch by micro-batch.

# COMMAND ----------

from dq_framework.pipeline import make_foreach_batch

(spark.readStream.table(BRONZE)
    .writeStream
    .foreachBatch(make_foreach_batch(config, SILVER, QUARANTINE, METRICS))
    .option("checkpointLocation", f"/Volumes/<catalog>/<schema>/<volume>/_checkpoints/customers_dq")
    .trigger(availableNow=True)
    .start())
