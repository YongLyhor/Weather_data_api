from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.sensors.external_task_sensor import ExternalTaskSensor

default_args = {
    'owner': 'admin', 
    'depends_on_past': False,
    'start_date': datetime(2026, 3, 20),
    'retries': 2,
    'retry_delay': timedelta(minutes=2),
    'catchup': False,
}

dag = DAG(
    dag_id='weather_data_pipeline_orchestrator',
    default_args=default_args,
    description='Main orchestrator for complete weather data pipeline',
    schedule_interval=timedelta(minutes=10),  # Run every 10 minutes
    max_active_runs=1,
)

# Sensor to wait for weather data ingestion to complete
wait_for_weather_ingestion = ExternalTaskSensor(
    task_id='wait_for_weather_ingestion',
    external_dag_id='weather_api_orchestrator',
    external_task_id='ingest_weather_data',
    timeout=600,  # 10 minutes timeout
    poke_interval=30,  # Check every 30 seconds
    dag=dag,
)

# Trigger dbt analytics pipeline
trigger_dbt_analytics = BashOperator(
    task_id='trigger_dbt_analytics',
    bash_command='echo "Triggering dbt analytics pipeline..."',
    dag=dag,
)

# Sensor to wait for dbt analytics to complete
wait_for_dbt_completion = ExternalTaskSensor(
    task_id='wait_for_dbt_completion',
    external_dag_id='dbt_weather_analytics',
    external_task_id='dbt_docs_generate', # Wait for final task
    timeout=600,
    poke_interval=30,
    dag=dag,
)

# Final notification or cleanup task
pipeline_completion_notification = BashOperator(
    task_id='pipeline_completion_notification',
    bash_command='echo "Weather data pipeline completed successfully! Data is ready for dashboards."',
    dag=dag,
)

# Define dependencies
wait_for_weather_ingestion >> trigger_dbt_analytics >> wait_for_dbt_completion >> pipeline_completion_notification