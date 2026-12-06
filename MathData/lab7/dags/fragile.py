"""Часть 3. Повторы и правила запуска. DAG уже написан: предскажите и объясните состояния задач.

flaky   — падает с первой попытки, со второй проходит;
broken  — падает всегда;
report  — ждёт обе (правило по умолчанию all_success);
cleanup — должна выполниться при любом исходе (all_done).
"""
from datetime import timedelta

import pendulum
from airflow.providers.standard.operators.python import PythonOperator
from airflow.sdk import DAG

LOGIN = "student"


def flaky(ti, **_):
    print("Попытка номер", ti.try_number)
    if ti.try_number < 2:
        raise RuntimeError("Источник не ответил, попробуем ещё раз")


def broken(**_):
    raise RuntimeError("В исходных данных нет обязательной колонки")


def say(text):
    return lambda **_: print(text)


with DAG(
    dag_id=f"{LOGIN}_fragile",
    schedule=None,
    start_date=pendulum.datetime(2026, 11, 1, tz="UTC"),
    default_args={"owner": LOGIN, "retries": 2, "retry_delay": timedelta(seconds=20)},
    tags=[LOGIN],
):
    t_flaky = PythonOperator(task_id="flaky", python_callable=flaky)
    t_broken = PythonOperator(task_id="broken", python_callable=broken, retries=1)
    report = PythonOperator(task_id="report", python_callable=say("Отчёт собран"))
    cleanup = PythonOperator(task_id="cleanup", python_callable=say("Временные файлы удалены"),
                             trigger_rule="all_done")

    [t_flaky, t_broken] >> report >> cleanup.as_teardown()
