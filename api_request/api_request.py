import requests

api_key = "76f821e8a747ae4368815acb3a50795f"
api_url = f"http://api.weatherstack.com/current?access_key={api_key}&query=New York"

def fetch_data():
    print("Fetching weather data from weatherstack API...")
    try:
        response = requests.get(api_url)
        response.raise_for_status()  # Check if the request was successful
        print(f"API response received successfully. Response Status Code: {response.status_code}")
        return response.json()
    except requests.RequestException as e:
        print(f"Error fetching data from API: {e}")
        return None

fetch_data()

def mock_fetch_data():
    print("Mock fetching weather data...")
    mock_response = {
        "current": {
            "temperature": 20,
            "weather_descriptions": ["Partly cloudy"],
            "wind_speed": 10,
            "humidity": 60
        },
        "location": {
            "name": "New York",
            "localtime": "2024-03-20 15:30",
            "utc_offset": "-4.0"
        }
    }
    return mock_response