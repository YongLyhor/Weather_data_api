from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.python import PythonOperator

default_args = {
    'owner': 'admin',
    'depends_on_past': False,
    'start_date': datetime(2026, 3, 20),
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
    'catchup': False,
}

dag = DAG(
    dag_id='dbt_weather_analytics',
    default_args=default_args,
    description='dbt models for weather data analytics',
    schedule_interval=timedelta(minutes=5),  # Run every 5 minutes
    max_active_runs=1,  # Prevent overlapping runs
)

# dbt debug task to check connection
dbt_debug = BashOperator(
    task_id='dbt_debug',
    bash_command='docker exec dbt_container dbt debug --profiles-dir /usr/app/dbt',
    dag=dag,
)

# dbt deps task to install dependencies  
dbt_deps = BashOperator(
    task_id='dbt_deps',
    bash_command='docker exec dbt_container dbt deps --profiles-dir /usr/app/dbt',
    dag=dag,
)

# dbt run staging models
dbt_run_staging = BashOperator(
    task_id='dbt_run_staging',
    bash_command='docker exec dbt_container dbt run --profiles-dir /usr/app/dbt --models staging',
    dag=dag,
)

# dbt test staging models
dbt_test_staging = BashOperator(
    task_id='dbt_test_staging', 
    bash_command='docker exec dbt_container dbt test --profiles-dir /usr/app/dbt --models staging',
    dag=dag,
)

# dbt run marts models
dbt_run_marts = BashOperator(
    task_id='dbt_run_marts',
    bash_command='docker exec dbt_container dbt run --profiles-dir /usr/app/dbt --models marts',
    dag=dag,
)

# dbt test marts models
dbt_test_marts = BashOperator(
    task_id='dbt_test_marts',
    bash_command='docker exec dbt_container dbt test --profiles-dir /usr/app/dbt --models marts',
    dag=dag,
)

# dbt docs generate
dbt_docs = BashOperator(
    task_id='dbt_docs_generate',
    bash_command='docker exec dbt_container dbt docs generate --profiles-dir /usr/app/dbt',
    dag=dag,
)

# Define task dependencies
dbt_debug >> dbt_deps >> dbt_run_staging >> dbt_test_staging
dbt_test_staging >> dbt_run_marts >> dbt_test_marts >> dbt_docs