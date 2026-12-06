"""Дневная витрина «Синицы» по федеральным округам.

Запуск (это делает Airflow, через spark_job):
    spark-submit district_daily.py <ds> <src> <dst>

Берёт операции за один день txn_date = ds и пишет агрегат в <dst>/txn_date=<ds>/.
Сводку (сколько строк прочитано и записано) кладёт в /airflow/xcom/return.json —
Airflow заберёт её как XCom задачи.

Скрипт можно проверить в Jupyter до загрузки — см. часть 5 ноутбука.
"""
import json
import os
import sys

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

ds, src, dst = sys.argv[1], sys.argv[2], sys.argv[3]

spark = SparkSession.builder.appName(f"district_daily-{ds}").getOrCreate()

day = spark.read.parquet(src).filter(F.col("txn_date") == F.lit(ds).cast("date"))

# По каждому federal_district:
#   txn_cnt       — число операций;
#   approved_rub  — сумма amount_rub по операциям со status = "approved";
#   decline_share — доля операций со status = "declined".
# Колонку txn_date в результат не добавляйте: дата будет в имени каталога txn_date=<ds>.
result = day.groupBy("federal_district").agg(
    F.count("*").alias("txn_cnt"),
    F.sum(F.when(F.col("status") == "approved", F.col("amount_rub")).otherwise(0)).alias("approved_rub"),
    (F.sum(F.when(F.col("status") == "declined", 1).otherwise(0)) / F.count("*")).alias("decline_share"),
)


out = f"{dst.rstrip('/')}/txn_date={ds}"
result.coalesce(1).write.mode("overwrite").parquet(out)

rows_in = day.count()
rows_out = spark.read.parquet(out).count()
summary = {"ds": ds, "rows_in": rows_in, "rows_out": rows_out, "path": out}
print("summary:", summary)

if os.path.isdir("/airflow/xcom"):
    with open("/airflow/xcom/return.json", "w") as f:
        json.dump(summary, f)

spark.stop()
