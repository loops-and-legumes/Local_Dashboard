import requests
import pandas as pd
from datetime import datetime
import config


WMO_WEATHER_CODES = {
    0: ("Clear sky", "☀️"),
    1: ("Mainly clear", "🌤️"),
    2: ("Partly cloudy", "⛅"),
    3: ("Overcast", "☁️"),
    45: ("Foggy", "🌫️"),
    48: ("Depositing rime fog", "🌫️"),
    51: ("Light drizzle", "🌦️"),
    53: ("Moderate drizzle", "🌦️"),
    55: ("Dense drizzle", "🌧️"),
    56: ("Light freezing drizzle", "🌧️"),
    57: ("Dense freezing drizzle", "🌧️"),
    61: ("Slight rain", "🌧️"),
    63: ("Moderate rain", "🌧️"),
    65: ("Heavy rain", "🌧️"),
    66: ("Light freezing rain", "🌧️"),
    67: ("Heavy freezing rain", "🌧️"),
    71: ("Slight snowfall", "🌨️"),
    73: ("Moderate snowfall", "🌨️"),
    75: ("Heavy snowfall", "🌨️"),
    77: ("Snow grains", "🌨️"),
    80: ("Slight rain showers", "🌦️"),
    81: ("Moderate rain showers", "🌦️"),
    82: ("Violent rain showers", "🌧️"),
    85: ("Slight snow showers", "🌨️"),
    86: ("Heavy snow showers", "🌨️"),
    95: ("Thunderstorm", "⛈️"),
    96: ("Thunderstorm with slight hail", "⛈️"),
    99: ("Thunderstorm with heavy hail", "⛈️"),
}


def fetch_current_weather():
    """Fetch current weather conditions from Open-Meteo."""
    params = {
        "latitude": config.LATITUDE,
        "longitude": config.LONGITUDE,
        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m,wind_direction_10m,precipitation",
        "timezone": "Europe/London",
        "wind_speed_unit": "mph",
    }
    resp = requests.get(config.WEATHER_API_URL, params=params, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    current = data["current"]

    weather_code = current["weather_code"]
    description, icon = WMO_WEATHER_CODES.get(weather_code, ("Unknown", "❓"))

    return {
        "temperature": current["temperature_2m"],
        "feels_like": current["apparent_temperature"],
        "humidity": current["relative_humidity_2m"],
        "wind_speed": current["wind_speed_10m"],
        "wind_direction": current["wind_direction_10m"],
        "precipitation": current["precipitation"],
        "description": description,
        "icon": icon,
        "time": current["time"],
    }


def fetch_forecast():
    """Fetch 7-day forecast from Open-Meteo."""
    params = {
        "latitude": config.LATITUDE,
        "longitude": config.LONGITUDE,
        "daily": "temperature_2m_max,temperature_2m_min,weather_code,precipitation_sum,wind_speed_10m_max",
        "timezone": "Europe/London",
        "wind_speed_unit": "mph",
        "forecast_days": 7,
    }
    resp = requests.get(config.WEATHER_API_URL, params=params, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    daily = data["daily"]

    rows = []
    for i in range(len(daily["time"])):
        code = daily["weather_code"][i]
        desc, icon = WMO_WEATHER_CODES.get(code, ("Unknown", "❓"))
        date = datetime.strptime(daily["time"][i], "%Y-%m-%d")
        rows.append({
            "Date": date.strftime("%a %d %b"),
            "Conditions": f"{icon} {desc}",
            "High (°C)": daily["temperature_2m_max"][i],
            "Low (°C)": daily["temperature_2m_min"][i],
            "Rain (mm)": daily["precipitation_sum"][i],
            "Wind (mph)": daily["wind_speed_10m_max"][i],
        })

    return pd.DataFrame(rows)
