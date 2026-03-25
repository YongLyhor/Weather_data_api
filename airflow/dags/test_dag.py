from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator

# DAG configuration
default_args = {
    'owner': 'admin',
    'depends_on_past': False,
    'start_date': datetime(2026, 3, 20),
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

# Create DAG
dag = DAG(
    'weather_data_test',
    default_args=default_args,
    description='Test DAG for Weather Data Project',
    schedule_interval=None,  # Manual trigger
    catchup=False
)

# Simple test task
test_task = BashOperator(
    task_id='test_task',
    bash_command='echo "Weather Data Pipeline is working!"',
    dag=dag,
)