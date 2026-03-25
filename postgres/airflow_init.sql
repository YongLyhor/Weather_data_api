-- Create airflow database and user
CREATE DATABASE airflow_db;
CREATE USER airflow WITH PASSWORD 'db_password';
GRANT ALL PRIVILEGES ON DATABASE airflow_db TO airflow;