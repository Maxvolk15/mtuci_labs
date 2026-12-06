"""Часть 1. Первый DAG.

start → bash_date → python_date → end, раз в сутки.
Допишите код вместо `...` и загрузите файл ячейкой из ноутбука.
"""
from datetime import datetime

import pendulum
from airflow.providers.standard.operators.bash import BashOperator
from airflow.providers.standard.operators.empty import EmptyOperator
from airflow.providers.standard.operators.python import PythonOperator
from airflow.sdk import DAG

LOGIN = "student"  # ваш логин FreeIPA, например "ivanov-i_bvt-100-1"


def print_dates(logical_date, **_):
    # Airflow сам передаст в функцию logical_date: имена аргументов он сверяет с контекстом запуска.
    print("Сейчас на воркере:", datetime.now().isoformat(timespec="seconds"))
    print("logical_date этого запуска:", logical_date)


with DAG(
    dag_id=f"{LOGIN}_hello",
    schedule="@daily",                    # раз в сутки
    start_date=pendulum.datetime(2026, 11, 1, tz="Europe/Moscow"),
    default_args={"owner": LOGIN},
    tags=[LOGIN],
):
    start = EmptyOperator(task_id="start")
    bash_date = BashOperator(task_id="bash_date", bash_command='date && echo "ds = {{ ds }}"')   # date и строка "ds = {{ ds }}"
    python_date = PythonOperator(task_id="python_date", python_callable=print_dates)             # PythonOperator с print_dates
    end = EmptyOperator(task_id="end")

    start >> bash_date >> python_date >> end                              # порядок: start, bash_date, python_date, end
