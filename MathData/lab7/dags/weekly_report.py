"""Бонусное задание 1. Запуск по данным (Asset).

У этого DAG нет расписания по времени: он должен запускаться, когда txn_daily
обновит витрину district_daily (задача publish с outlets=[DISTRICT_DAILY]).
"""
import pendulum
from airflow.providers.standard.operators.python import PythonOperator
from airflow.sdk import DAG, Asset

LOGIN = "student"
DISTRICT_DAILY = Asset(f"s3://students/{LOGIN}/airflow/district_daily")


def show_events(triggering_asset_events, **_):
    # triggering_asset_events: {asset: [событие, ...]}. У события есть
    # source_dag_id, source_task_id, source_run_id. Напечатайте их.
    for dataset_uri, events in triggering_asset_events.items():
        for event in events:
            print(
                f"Dataset: {dataset_uri} | "
                f"task: {event.source_task_id} | "
                f"dag_run: {event.source_dag_id}/{event.source_run_id}"
            )


with DAG(
    dag_id=f"{LOGIN}_weekly_report",
    schedule=[DISTRICT_DAILY],                    # список Asset'ов, по обновлению которых запускаться
    start_date=pendulum.datetime(2026, 11, 1, tz="UTC"),
    default_args={"owner": LOGIN},
    tags=[LOGIN],
):
    PythonOperator(task_id="show_events", python_callable=show_events)
