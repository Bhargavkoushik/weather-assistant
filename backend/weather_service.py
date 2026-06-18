import requests
import logging

logger = logging.getLogger("weather-assistant.service")

def fetch_weather(location: str) -> dict:
    """Gets real-time detailed weather information for a given location using the Open-Meteo API.

    Args:
        location: A string containing the location/city name (e.g., "London", "New York").

    Returns:
        A dictionary with the weather metrics and conditions.
    """
    try:
        # Step 1: Geocode location to latitude/longitude
        geocode_url = f"https://geocoding-api.open-meteo.com/v1/search?name={location}&count=1&language=en&format=json"
        geo_response = requests.get(geocode_url, timeout=10)
        geo_response.raise_for_status()
        geo_data = geo_response.json()
        
        if not geo_data.get("results"):
            return {"status": "error", "message": f"Could not find location coordinates for '{location}'."}
            
        result = geo_data["results"][0]
        lat = result["latitude"]
        lon = result["longitude"]
        name = result.get("name", location)
        country = result.get("country", "")
        
        # Step 2: Fetch detailed weather data
        # Fetching current conditions and daily variables for sunrise/sunset with local timezone
        weather_url = (
            f"https://api.open-meteo.com/v1/forecast?"
            f"latitude={lat}&longitude={lon}&"
            f"current=temperature_2m,relative_humidity_2m,apparent_temperature,surface_pressure,wind_speed_10m,weather_code&"
            f"daily=sunrise,sunset&timezone=auto"
        )
        weather_response = requests.get(weather_url, timeout=10)
        weather_response.raise_for_status()
        weather_data = weather_response.json()
        
        current = weather_data.get("current")
        daily = weather_data.get("daily")
        
        if not current:
            return {"status": "error", "message": f"Could not retrieve current weather data for {name}."}
            
        temp = current.get("temperature_2m")
        feels_like = current.get("apparent_temperature", temp)
        humidity = current.get("relative_humidity_2m")
        pressure = current.get("surface_pressure")
        wind = current.get("wind_speed_10m")
        weathercode = current.get("weather_code", 0)
        
        # Parse Sunrise & Sunset
        sunrise_time = "--:--"
        sunset_time = "--:--"
        if daily:
            sunrise_list = daily.get("sunrise", [])
            if sunrise_list:
                # Format: "2026-06-18T05:24" -> "05:24"
                sunrise_time = sunrise_list[0].split("T")[-1]
            sunset_list = daily.get("sunset", [])
            if sunset_list:
                sunset_time = sunset_list[0].split("T")[-1]
        
        # WMO Weather interpretation codes mapping to (description, emoji/icon)
        wmo_codes = {
            0: ("Clear sky", "☀️"),
            1: ("Mainly clear", "🌤️"),
            2: ("Partly cloudy", "⛅"),
            3: ("Overcast", "☁️"),
            45: ("Fog", "🌫️"),
            48: ("Depositing rime fog", "🌫️"),
            51: ("Light drizzle", "🌧️"),
            53: ("Moderate drizzle", "🌧️"),
            55: ("Dense drizzle", "🌧️"),
            61: ("Slight rain", "🌧️"),
            63: ("Moderate rain", "🌧️"),
            65: ("Heavy rain", "🌧️"),
            71: ("Slight snow fall", "❄️"),
            73: ("Moderate snow fall", "❄️"),
            75: ("Heavy snow fall", "❄️"),
            77: ("Snow grains", "❄️"),
            80: ("Slight rain showers", "🌦️"),
            81: ("Moderate rain showers", "🌦️"),
            82: ("Violent rain showers", "⛈️"),
            85: ("Slight snow showers", "❄️"),
            86: ("Heavy snow showers", "❄️"),
            95: ("Thunderstorm", "⛈️"),
            96: ("Thunderstorm with slight hail", "⛈️"),
            99: ("Thunderstorm with heavy hail", "⛈️")
        }
        description, icon = wmo_codes.get(weathercode, ("Unknown conditions", "❓"))
        
        location_str = f"{name}, {country}" if country else name
        message = (
            f"Weather in {location_str}: {description} {icon}. "
            f"Temperature: {temp}°C, feels like {feels_like}°C. "
            f"Humidity: {humidity}%, Wind Speed: {wind} km/h. "
            f"Sunrise: {sunrise_time}, Sunset: {sunset_time}."
        )
        
        return {
            "status": "success",
            "location": location_str,
            "condition": description,
            "icon": icon,
            "temperature": temp,
            "feels_like": feels_like,
            "humidity": humidity,
            "pressure": pressure,
            "wind_speed": wind,
            "sunrise": sunrise_time,
            "sunset": sunset_time,
            "message": message
        }
    except Exception as e:
        logger.error(f"Error fetching weather: {str(e)}", exc_info=True)
        return {"status": "error", "message": f"Error retrieving weather for '{location}': {str(e)}"}
