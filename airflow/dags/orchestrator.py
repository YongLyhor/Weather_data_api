import sys
import os
from airflow import DAG
from datetime import datetime, timedelta
from airflow.operators.python import PythonOperator

# Import the weather data pipeline function
from weather_data_pipeline import weather_pipeline_main

def safe_weather_callable():
    """Safe wrapper for weather data pipeline"""
    try:
        result = weather_pipeline_main()
        return result
    except Exception as e:
        print(f"Weather pipeline failed: {e}")
        raise
    
default_args = {
    'owner': 'admin',
    'depends_on_past': False,
    'start_date': datetime(2026, 3, 20),  # Updated to current date
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
    'catchup': False,
}

dag = DAG(
    dag_id='weather_data_orchestrator',
    default_args=default_args,
    description='Orchestrator DAG for Weather Data Pipeline',
    schedule_interval=timedelta(minutes=1)
)

with dag:
    weather_ingest_task = PythonOperator(
        task_id='ingest_weather_data',
        python_callable=safe_weather_callable
    )