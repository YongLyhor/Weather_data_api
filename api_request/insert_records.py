import psycopg2
from api_request import mock_fetch_data

def connect_to_db():
    print("Connecting to the database...")
    try:
        conn = psycopg2.connect(
            host="localhost",
            port=5000,
            database="weather_data_db",
            user="postgres",
            password="db_password"
        )
        print(f"Database connection established successfully. Connection object: {conn}")
        return conn     
    except psycopg2.Error as e:
        print(f"Error connecting to the database: {e}")
        raise

def create_table(conn):  # Renamed function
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


def main():
    conn = None  # Initialize to None
    try:
        data = mock_fetch_data() 
        conn = connect_to_db()
        create_table(conn)
        insert_records(conn, data)
        print("Weather data pipeline completed successfully!")
        
    except Exception as e:
        print(f"An error occurred: {e}")
        
    finally:
        if conn:  # Simpler check
            conn.close()
            print("Database connection closed.")

# Don't forget to call main()
if __name__ == "__main__":
    main()