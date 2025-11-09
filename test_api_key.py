#!/usr/bin/env python3
"""
Test OpenWeatherMap API key
"""

import requests

def test_api_key():
    """Test the OpenWeatherMap API key"""
    api_key = '2b87d1593057691bf16f52aa4e5a847b'
    url = 'http://api.openweathermap.org/data/2.5/weather'
    params = {
        'q': 'Dindigul',
        'appid': api_key,
        'units': 'metric'
    }

    try:
        print(f"🔑 Testing API key: {api_key[:8]}...")
        response = requests.get(url, params=params, timeout=10)
        print(f"📡 Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ API Key is working!")
            print(f"📍 Location: {data['name']}, {data['sys']['country']}")
            print(f"🌡️ Temperature: {data['main']['temp']}°C")
            print(f"☁️ Weather: {data['weather'][0]['description']}")
            print(f"💧 Humidity: {data['main']['humidity']}%")
            return True
        else:
            print(f"❌ API Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Request failed: {e}")
        return False

if __name__ == "__main__":
    test_api_key()