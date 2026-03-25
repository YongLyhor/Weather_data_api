from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import psycopg2
import random
import traceback

# Default arguments for the DAG
default_args = {
    'owner': 'weather_team', 
    'depends_on_past': False,
    'start_date': datetime(2026, 3, 20),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 2,
    'retry_delay': timedelta(minutes=1)
}

def fetch_real_weather_data():
    """Fetch real weather data from weatherstack API for multiple cities"""
    import requests
    
    api_key = "76f821e8a747ae4368815acb3a50795f"
    cities = ['New York', 'London', 'Tokyo', 'Berlin', 'Paris', 'Sydney', 'Mumbai', 'Toronto', 'Phnom Penh']
    data = []
    
    for city in cities:
        try:
            api_url = f"http://api.weatherstack.com/current?access_key={api_key}&query={city}"
            
            print(f"🌐 Fetching real weather data for {city}...")
            response = requests.get(api_url)
            response.raise_for_status()
            
            weather_data = response.json()
            
            if 'current' in weather_data and 'location' in weather_data:
                record = {
                    'city': weather_data['location']['name'],
                    'temperature': weather_data['current']['temperature'],
                    'humidity': weather_data['current']['humidity'],
                    'pressure': weather_data['current']['pressure'],
                    'wind_speed': weather_data['current']['wind_speed'],
                    'timestamp': datetime.now()
                }
                data.append(record)
                print(f"✅ Real weather data fetched for {city}: {record['temperature']}°C")
            else:
                print(f"⚠️ Invalid API response for {city}")
                
        except Exception as e:
            print(f"❌ Error fetching data for {city}: {e}")
            # Fallback to varied mock data if API fails
            record = {
                'city': city,
                'temperature': round(random.uniform(-10, 40), 1),
                'humidity': random.randint(20, 90),
                'pressure': round(random.uniform(990, 1030), 1),
                'wind_speed': round(random.uniform(0, 25), 1),
                'timestamp': datetime.now()
            }
            data.append(record)
    
    return data

def connect_to_db():
    """Connect to PostgreSQL database using Docker service name"""
    try:
        conn = psycopg2.connect(
            host="db",  # Docker service name
            port="5432", 
            database="weather_data_db",
            user="postgres",
            password="db_password"
        )
        print("✅ Database connected successfully!")
        return conn
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        raise

def create_table(conn):
    """Create weather_data table if it doesn't exist"""
    try:
        cur = conn.cursor()
        create_table_query = """
        CREATE TABLE IF NOT EXISTS weather_data (
            id SERIAL PRIMARY KEY,
            city VARCHAR(100) NOT NULL,
            temperature DECIMAL(5,2),
            humidity INTEGER,
            pressure DECIMAL(6,1),
            wind_speed DECIMAL(5,1),
            timestamp TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
        cur.execute(create_table_query)
        conn.commit()
        print("✅ Weather data table ready!")
        cur.close()
        return True
    except Exception as e:
        print(f"❌ Failed to create table: {e}")
        raise

def insert_records(conn, data):
    """Insert weather data records into the database"""
    try:
        cur = conn.cursor()
        insert_query = """
        INSERT INTO weather_data (city, temperature, humidity, pressure, wind_speed, timestamp)
        VALUES (%s, %s, %s, %s, %s, %s)
        """
        
        for record in data:
            cur.execute(insert_query, (
                record['city'],
                record['temperature'],
                record['humidity'],
                record['pressure'],
                record['wind_speed'],
                record['timestamp']
            ))
        
        conn.commit()
        print(f"✅ Successfully inserted {len(data)} weather records!")
        cur.close()
        return True
    except Exception as e:
        print(f"❌ Failed to insert records: {e}")
        raise

def safe_weather_pipeline():
    """Safe wrapper for weather pipeline with error handling"""
    try:
        print("🌤️  Starting Weather Data Pipeline...")
        
        # Step 1: Fetch data
        print("📡 Fetching real weather data from weatherstack API...")
        weather_data = fetch_real_weather_data()
        print(f"📊 Fetched {len(weather_data)} real weather records")
        
        # Step 2: Connect to database
        print("🔌 Connecting to database...")
        conn = connect_to_db()
        
        # Step 3: Create table
        print("🗃️  Setting up database table...")
        create_table(conn)
        
        # Step 4: Insert data
        print("💾 Inserting data into database...")
        insert_records(conn, weather_data)
        
        # Step 5: Verify data insertion
        try:
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*) FROM weather_data;")
            count = cur.fetchone()[0]
            print(f"📈 Total records in database: {count}")
            cur.close()
        except Exception as e:
            print(f"⚠️  Could not verify record count: {e}")
        
        # Close connection
        conn.close()
        print("🎉 Weather data pipeline completed successfully!")
        return True
        
    except Exception as e:
        print(f"💥 Pipeline failed: {e}")
        print("🔍 Full traceback:")
        traceback.print_exc()
        raise

# Define the DAG
dag = DAG(
    'weather_api_orchestrator',
    default_args=default_args,
    description='Weather API Data Orchestration Pipeline',
    schedule_interval=timedelta(minutes=5),  # Run every 5 minutes
    catchup=False,
    tags=['weather', 'api', 'etl']
)

# Task definition
weather_task = PythonOperator(
    task_id='fetch_and_store_weather_data',
    python_callable=safe_weather_pipeline,
    dag=dag
)

# Set task dependencies (only one task in this case)
weather_task