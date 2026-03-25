import psycopg2
import random
from datetime import datetime, timedelta
import time

def mock_fetch_data():
    """Mock function to simulate fetching weather data from an API"""
    cities = ['New York', 'London', 'Tokyo', 'Berlin', 'Paris', 'Sydney', 'Mumbai', 'Toronto']
    data = []
    
    for i in range(10):  # Generate 10 records
        record = {
            'city': random.choice(cities),
            'temperature': round(random.uniform(-10, 40), 1),  # Temperature in Celsius
            'humidity': random.randint(20, 90),  # Humidity percentage
            'pressure': round(random.uniform(990, 1030), 1),  # Pressure in hPa
            'wind_speed': round(random.uniform(0, 25), 1),  # Wind speed in km/h
            'timestamp': datetime.now() - timedelta(hours=random.randint(0, 24))
        }
        data.append(record)
    
    return data

def connect_to_db():
    """Connect to PostgreSQL database"""
    try:
        conn = psycopg2.connect(
            host="localhost",
            port="5000", 
            database="weather_data_db",
            user="postgres",
            password="db_password"
        )
        print("✅ Database connected successfully!")
        return conn
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return None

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
        return False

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
        return False

def weather_pipeline_main():
    """Main function to run the weather data pipeline"""
    print("🌤️  Starting Weather Data Pipeline...")
    
    # Step 1: Fetch data
    print("📡 Fetching weather data...")
    weather_data = mock_fetch_data()
    print(f"📊 Fetched {len(weather_data)} weather records")
    
    # Step 2: Connect to database
    print("🔌 Connecting to database...")
    conn = connect_to_db()
    if not conn:
        return False
    
    # Step 3: Create table
    print("🗃️  Setting up database table...")
    if not create_table(conn):
        conn.close()
        return False
    
    # Step 4: Insert data
    print("💾 Inserting data into database...")
    if not insert_records(conn, weather_data):
        conn.close()
        return False
    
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

if __name__ == "__main__":
    success = weather_pipeline_main()
    if success:
        exit(0)
    else:
        exit(1)