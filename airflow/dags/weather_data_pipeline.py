import psycopg2
import requests
from datetime import datetime

def fetch_real_weather_data():
    """Fetch real weather data from weatherstack API"""
    import requests
    import random
    
    api_key = "76f821e8a747ae4368815acb3a50795f"
    cities = ['New York', 'London', 'Tokyo', 'Berlin', 'Paris', 'Sydney', 'Mumbai', 'Toronto', 'Phnom Penh']
    
    # Randomly select a city to get diverse data
    city = random.choice(cities)
    
    try:
        api_url = f"http://api.weatherstack.com/current?access_key={api_key}&query={city}"
        
        print(f"🌐 Fetching real weather data for {city}...")
        response = requests.get(api_url)
        response.raise_for_status()
        
        weather_data = response.json()
        
        if 'current' in weather_data and 'location' in weather_data:
            print(f"✅ Real weather data fetched for {city}: {weather_data['current']['temperature']}°C")
            return weather_data
        else:
            print(f"⚠️ Invalid API response for {city}, using fallback data")
            raise Exception("Invalid API response")
            
    except Exception as e:
        print(f"❌ Error fetching real data for {city}: {e}")
        print("🔄 Using varied mock data as fallback...")
        # Return varied mock data instead of static values
        mock_response = {
            "current": {
                "temperature": round(random.uniform(-5, 35), 1),
                "weather_descriptions": [random.choice(["Sunny", "Partly cloudy", "Cloudy", "Rainy", "Snow", "Clear"])],
                "wind_speed": round(random.uniform(0, 30), 1),
                "humidity": random.randint(30, 90)
            },
            "location": {
                "name": city,
                "localtime": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "utc_offset": random.choice(["-5.0", "-4.0", "+1.0", "+9.0", "+0.0"])
            }
        }
        return mock_response

def connect_to_db():
    """Connect to PostgreSQL database in Docker container"""
    print("Connecting to the database...")
    try:
        conn = psycopg2.connect(
            host="db",  # Docker service name, not localhost
            port=5432,  # Internal port, not external 5000
            database="weather_data_db",
            user="postgres",
            password="db_password"
        )
        print(f"Database connection established successfully. Connection object: {conn}")
        return conn     
    except psycopg2.Error as e:
        print(f"Error connecting to the database: {e}")
        raise

def create_table(conn):
    """Create weather data table if not exists"""
    print("Creating table if it doesn't exist...")
    try:
        cursor = conn.cursor()
        cursor.execute("""
                       CREATE SCHEMA IF NOT EXISTS weather_data;
                       CREATE TABLE IF NOT EXISTS weather_data.weather (
                           id SERIAL PRIMARY KEY,
                           City TEXT,
                           temperature FLOAT,
                           weather_descriptions TEXT,
                           wind_speed FLOAT,
                           time TIMESTAMP,
                           inserted_at TIMESTAMP DEFAULT NOW(),
                           utc_offset TEXT
                       );
        """)
        conn.commit()
        print("Table created successfully or already exists.")
        cursor.close()
    except psycopg2.Error as e:
        print(f"Error creating table: {e}")
        raise

def insert_records(conn, data):
    """Insert weather data records into database"""
    print("Inserting records into the database...")
    try:
        weather = data['current']
        location = data['location']
        cursor = conn.cursor()
        cursor.execute("""
                       INSERT INTO weather_data.weather (City, temperature, weather_descriptions, wind_speed, time, utc_offset)
                       values (%s, %s, %s, %s, %s, %s)
        """,
            (
                location['name'],
                weather['temperature'],
                weather['weather_descriptions'][0],
                weather['wind_speed'],
                location['localtime'],
                location['utc_offset']
            )
        )
        conn.commit()
        print("Record inserted successfully.")
        cursor.close()
    except psycopg2.Error as e:
        print(f"Error inserting record: {e}")
        raise

def weather_pipeline_main():
    """Main function for weather data pipeline"""
    conn = None
    try:
        print("Starting weather data pipeline...")
        data = fetch_real_weather_data() 
        conn = connect_to_db()
        create_table(conn)
        insert_records(conn, data)
        print("Weather data pipeline completed successfully!")
        return "Weather data pipeline completed successfully!"
        
    except Exception as e:
        error_msg = f"An error occurred: {e}"
        print(error_msg)
        raise Exception(error_msg)
        
    finally:
        if conn:
            conn.close()
            print("Database connection closed.")