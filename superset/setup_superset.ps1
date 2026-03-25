# Superset setup script for weather data dashboard (PowerShell)
# This script should be run after Superset container is up

Write-Host "Setting up Superset for Weather Data Dashboard..." -ForegroundColor Green

# Wait for Superset to be ready
Write-Host "Waiting for Superset to initialize..." -ForegroundColor Yellow
Start-Sleep -Seconds 45

try {
    # Test if Superset container is running
    $containerStatus = docker ps --filter "name=superset_container" --format "{{.Status}}"
    
    if ($containerStatus -match "Up") {
        Write-Host "Superset container is running. Setting up database connection..." -ForegroundColor Green
        
        # Create database connection
        Write-Host "Creating Weather Analytics database connection..." -ForegroundColor Yellow
        docker exec superset_container superset add-database --database-name "Weather Analytics DB" --uri "postgresql+psycopg2://postgres:db_password@db:5432/weather_data_db"
        
        # Refresh datasets
        Write-Host "Refreshing Superset metadata..." -ForegroundColor Yellow
        docker exec superset_container superset sync-tags
        
        Write-Host "Superset setup completed successfully!" -ForegroundColor Green
        Write-Host ""
        Write-Host "=== ACCESS INFORMATION ===" -ForegroundColor Cyan
        Write-Host "Superset URL: http://localhost:8088" -ForegroundColor White
        Write-Host "Username: admin" -ForegroundColor White  
        Write-Host "Password: admin" -ForegroundColor White
        Write-Host ""
        Write-Host "=== AVAILABLE TABLES FOR DASHBOARDS ===" -ForegroundColor Cyan
        Write-Host "- weather_data.weather (Raw data)" -ForegroundColor White
        Write-Host "- weather_data.daily_weather_summary (Aggregated daily data)" -ForegroundColor White
        Write-Host "- weather_data.temperature_trends (Trend analysis)" -ForegroundColor White
        
    } else {
        Write-Host "ERROR: Superset container is not running!" -ForegroundColor Red
        Write-Host "Please run: docker compose up -d" -ForegroundColor Yellow
    }
    
} catch {
    Write-Host "ERROR: Failed to setup Superset - $_" -ForegroundColor Red
}