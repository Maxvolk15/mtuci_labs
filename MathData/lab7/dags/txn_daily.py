"""Части 4–5. Дневная витрина по округам: S3 + Spark.

wait_ready → district_daily (Spark в поде) → quality → publish

- wait_ready ждёт отметку inbox/<ds>/_READY: «процессинг закрыл день»;
- district_daily считает агрегат за день и пишет его в district_daily/txn_date=<ds>/;
- quality проверяет сводку, которую Spark-задача вернула через XCom;
- publish отмечает, что витрина за день готова (Asset для бонусного задания).

Часть 4: допишите wait_ready и quality. Часть 5: district_daily.
"""
from datetime import timedelta

import pendulum
from airflow.exceptions import AirflowFailException
from airflow.providers.amazon.aws.sensors.s3 import S3KeySensor
from airflow.providers.standard.operators.python import PythonOperator
from airflow.sdk import DAG, Asset, CronDataIntervalTimetable

from stand_airflow import S3_CONN, spark_job

LOGIN = "student"
BASE = f"s3a://students/{LOGIN}/airflow"
SRC = "s3a://datasets/sinitsa/txn_zstd.parquet"
DISTRICT_DAILY = Asset(f"s3://students/{LOGIN}/airflow/district_daily")


def check_summary(ti, ds, **_):
    summary = ti.xcom_pull(task_ids="district_daily")
    print("Сводка Spark-задачи:", summary)
    # Часть 4. Две проверки. Если данные плохие — AirflowFailException(текст):
    # такая ошибка не повторяется по retries, задача сразу переходит в failed.
    # 1) за день не прочитано ни одной операции (summary["rows_in"] == 0);
    # 2) в результате не 8 строк — по числу федеральных округов (summary["rows_out"]).
    if summary is None:
        raise AirflowFailException("district_daily вернула пустой XCom")

    if summary.get("rows_in", 0) == 0:
        raise AirflowFailException(
            f"Нет входных данных за ds={summary.get('ds')}: summary={summary}"
        )

    if summary.get("rows_out", 0) != 8:
        raise AirflowFailException(
            f"Не дстаточно строк в выходных данных: summary={summary} (!=8)"
        )

    print("quality check passed:", summary)



with DAG(
    dag_id=f"{LOGIN}_txn_daily",
    schedule=CronDataIntervalTimetable("0 0 * * *", timezone="UTC"),
    start_date=pendulum.datetime(2026, 7, 1, tz="UTC"),
    end_date=pendulum.datetime(2026, 9, 5, tz="UTC"),  # включает ручной тест дня без данных
    catchup=False,
    max_active_runs=2,
    default_args={"owner": LOGIN, "retries": 1, "retry_delay": timedelta(minutes=1)},
    tags=[LOGIN],
):
    wait_ready = S3KeySensor(
        task_id="wait_ready",
        aws_conn_id=S3_CONN,
        bucket_name="students",
        bucket_key=f"{LOGIN}/airflow/inbox/{{{{ ds }}}}/_READY",              # f"{LOGIN}/airflow/inbox/" + "{{ ds }}/_READY"  — почему не одна f-строка?
        # mode="reschedule",  # "poke" или "reschedule"? Ответ — в ноутбуке, часть 4
        deferrable=True,
        poke_interval=30,
        timeout=15 * 60,
    )
    district_daily = spark_job(
        task_id="district_daily",
        script=f"{BASE}/jobs/district_daily.py",
        args=["{{ ds }}", SRC, f"{BASE}/district_daily"],                  # три аргумента скрипта: день, откуда читать, куда писать
        login=LOGIN,
    )
    quality = PythonOperator(task_id="quality", python_callable=check_summary)
    publish = PythonOperator(
        task_id="publish",
        python_callable=lambda ds, **_: print(f"Витрина за {ds} готова"),
        outlets=[DISTRICT_DAILY],
    )

    wait_ready >> district_daily >> quality >> publish
