"""Часть 2. Логическая дата, догоняющие запуски, идемпотентность.

Семь запусков за 1–7 июля 2026 года. Каждый запуск:
- печатает свою логическую дату и интервал данных (задача show);
- дописывает строку в общий журнал journal.txt (задача journal);
- кладёт отдельную отметку marks/<ds>.txt (задача mark — её пишете вы).
"""
import pendulum
from airflow.providers.amazon.aws.hooks.s3 import S3Hook
from airflow.providers.standard.operators.bash import BashOperator
from airflow.providers.standard.operators.python import PythonOperator
from airflow.sdk import DAG, CronDataIntervalTimetable

from stand_airflow import S3_CONN

LOGIN = "student"
BUCKET = "students"
BASE = f"{LOGIN}/airflow/calendar"


def append_to_journal(ds, **_):
    s3 = S3Hook(aws_conn_id=S3_CONN)
    key = f"{BASE}/journal.txt"
    old = s3.read_key(key, BUCKET) if s3.check_for_key(key, BUCKET) else ""
    s3.load_string(old + f"{ds} обработан\n", key, BUCKET, replace=True)


def mark_day(ds, **_):
    # Положите строку f"{ds} обработан\n" в объект f"{BASE}/marks/{ds}.txt" бакета BUCKET.
    # Подсказка: S3Hook(...).load_string(текст, ключ, бакет, replace=True)
    s3 = S3Hook(aws_conn_id=S3_CONN)
    key = f"{BASE}/marks/{ds}.txt"
    s3.load_string(f"{ds} обработан\n", key, BUCKET, replace=True)


with DAG(
    dag_id=f"{LOGIN}_calendar",
    schedule=CronDataIntervalTimetable("0 0 * * *", timezone="UTC"),
    start_date=pendulum.datetime(2026, 7, 1, tz="UTC"),
    end_date=pendulum.datetime(2026, 7, 7, tz="UTC"),
    catchup=True,
    max_active_runs=1,
    default_args={"owner": LOGIN},
    tags=[LOGIN],
):
    show = BashOperator(
        task_id="show",
        bash_command=('echo "ds={{ ds }}"; '
                      'echo "interval: {{ data_interval_start }} .. {{ data_interval_end }}"; '
                      'echo "run_id={{ run_id }}"'),
    )
    journal = PythonOperator(task_id="journal", python_callable=append_to_journal)
    mark = PythonOperator(task_id="mark", python_callable=mark_day)

    show >> [journal, mark]
