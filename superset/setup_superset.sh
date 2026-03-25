#!/bin/bash

# Superset setup script for weather data dashboard
# This script should be run after Superset container is up

echo "Setting up Superset for Weather Data Dashboard..."

# Wait for Superset to be ready
sleep 30

# Create database connection to PostgreSQL
echo "Creating database connection..."
docker exec superset_container superset add-database \
  --database-name "Weather Analytics DB" \
  --uri "postgresql+psycopg2://postgres:db_password@db:5432/weather_data_db"

# Import dashboard configuration (if you have one)
# docker exec superset_container superset import-dashboards -p /app/dashboard_config.json

# Set up sample datasets
echo "Setting up datasets..."
docker exec superset_container superset sync-tags

echo "Superset setup completed!"
echo "Access Superset at: http://localhost:8088"
echo "Username: admin"
echo "Password: admin"