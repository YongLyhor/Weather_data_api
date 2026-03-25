# Weather Data Engineering Pipeline

A complete data engineering solution with **Data Ingestion** → **dbt Analytics** → **Airflow Orchestration** → **Superset Dashboards**

## 🏗️ **Architecture**

```
Weather API → PostgreSQL → dbt Models → Superset Dashboard
     ↑              ↑           ↑            ↑
  Airflow      Airflow     Airflow      Real-time
  Ingestion    Pipeline    dbt Jobs     Dashboard
```

## 🚀 **Quick Start**

### **1. Start All Services**
```bash
docker compose up -d
```

This starts:
- **PostgreSQL** (port 5000)
- **Airflow Webserver** (port 8080) 
- **Airflow Scheduler** 
- **dbt Container**
- **Superset** (port 8088)

### **2. Initialize dbt Project**
```bash
# Initialize dbt project (one-time setup)
docker exec -it dbt_container dbt init weather_analytics --profiles-dir /usr/app/dbt
```

### **3. Access Services**

| Service | URL | Username | Password |
|---------|-----|----------|-----------|
| **Airflow** | http://localhost:8080 | admin | admin |
| **Superset** | http://localhost:8088 | admin | admin |
| **PostgreSQL** | localhost:5000 | postgres | db_password |

## 📊 **Available DAGs**

### **Data Pipeline DAGs:**
1. **`weather_api_orchestrator`** - Ingests weather data every minute
2. **`dbt_weather_analytics`** - Runs dbt models every 5 minutes  
3. **`weather_data_pipeline_orchestrator`** - Manages dependencies between DAGs

### **dbt Models:**
- **Staging**: `stg_weather_data` - Cleaned raw weather data
- **Marts**: 
  - `daily_weather_summary` - Daily aggregations
  - `temperature_trends` - Temperature trend analysis

## 🎛️ **Setup Steps**

### **Step 1: Start Pipeline**
1. Go to Airflow UI: http://localhost:8080
2. Enable the `weather_api_orchestrator` DAG
3. Enable the `dbt_weather_analytics` DAG
4. Enable the `weather_data_pipeline_orchestrator` DAG

### **Step 2: Run dbt Models**
```bash
# Run all dbt models
docker exec dbt_container dbt run --profiles-dir /usr/app/dbt

# Run and test models
docker exec dbt_container dbt run --profiles-dir /usr/app/dbt
docker exec dbt_container dbt test --profiles-dir /usr/app/dbt
```

### **Step 3: Setup Superset Dashboard**
```bash
# Run setup script (PowerShell)
.\superset\setup_superset.ps1

# Or manually:  
# 1. Go to http://localhost:8088
# 2. Login with admin/admin
# 3. Add database connection to PostgreSQL
# 4. Create datasets from dbt models
# 5. Build dashboards
```

## 📈 **Creating Dashboards**

### **Available Tables for Dashboards:**
- **`weather_data.weather`** - Raw weather data
- **`weather_data.daily_weather_summary`** - Daily aggregations 
- **`weather_data.temperature_trends`** - Trend analysis

### **Suggested Charts:**
1. **Temperature Over Time** - Line chart from `temperature_trends`
2. **Weather Distribution** - Pie chart of weather descriptions
3. **Temperature vs Wind Speed** - Scatter plot 
4. **Daily Summary Table** - Table from `daily_weather_summary`

## 🛠️ **Troubleshooting**

### **Common Issues:**
```bash
# Check container status
docker compose ps

# View logs
docker compose logs airflow-webserver
docker compose logs dbt_container  
docker compose logs superset_container

# Restart services
docker compose restart

# Reset everything (CAUTION: Deletes data)
docker compose down -v
docker compose up -d
```

### **dbt Issues:**
```bash
# Test dbt connection
docker exec dbt_container dbt debug --profiles-dir /usr/app/dbt

# Rebuild models
docker exec dbt_container dbt run --full-refresh --profiles-dir /usr/app/dbt
```

## 📁 **Project Structure**
```
Weather_data_Project/
├── airflow/dags/                    # Airflow DAG definitions
│   ├── orchestrator.py              # Weather data ingestion
│   ├── dbt_analytics_dag.py         # dbt model execution  
│   ├── pipeline_orchestrator.py     # DAG dependencies
│   └── weather_data_pipeline.py     # Weather data functions
├── dbt/                             # dbt project
│   ├── models/staging/              # Staging models
│   ├── models/marts/                # Analytics marts
│   ├── dbt_project.yml             # dbt configuration
│   └── profiles.yml                # Database connection
├── postgres/                        # PostgreSQL setup
│   └── airflow_init.sql            # Database initialization
├── superset/                        # Superset configuration  
│   ├── superset_config.py          # Superset settings
│   └── setup_superset.ps1          # Setup script
└── docker-compose.yml              # All services definition
```

## 🎯 **Next Steps**

1. **Monitor Pipeline**: Check Airflow for successful runs
2. **View Data**: Query PostgreSQL to see ingested data  
3. **Run Analytics**: Execute dbt models to create analytics tables
4. **Build Dashboards**: Create real-time dashboards in Superset
5. **Scale Up**: Add more weather locations, additional metrics, scheduling

## 🔧 **Advanced Usage**

### **Custom dbt Models**
- Add new models in `dbt/models/`
- Update `schema.yml` with documentation
- Run `dbt docs generate` for documentation

### **Custom DAGs**
- Add new DAGs in `airflow/dags/`
- Use sensors for complex dependencies
- Set appropriate schedules and retries

### **Dashboard Automation**
- Use Superset API for programmatic dashboard creation
- Set up alerts and notifications
- Configure refresh schedules

---

**🎉 Your complete Data Engineering Pipeline is ready!**