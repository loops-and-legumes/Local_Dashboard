import requests
import config


AQI_LEVELS = [
    (0, 20, "Good", "#4CAF50"),
    (20, 40, "Fair", "#8BC34A"),
    (40, 60, "Moderate", "#FFC107"),
    (60, 80, "Poor", "#FF9800"),
    (80, 100, "Very Poor", "#F44336"),
    (100, 500, "Hazardous", "#9C27B0"),
]


def get_aqi_level(aqi_value):
    """Return the AQI level description and colour for a given value."""
    if aqi_value is None:
        return "Unknown", "#999999"
    for low, high, label, colour in AQI_LEVELS:
        if low <= aqi_value < high:
            return label, colour
    return "Hazardous", "#9C27B0"


def fetch_air_quality():
    """Fetch current air quality data from Open-Meteo."""
    params = {
        "latitude": config.LATITUDE,
        "longitude": config.LONGITUDE,
        "current": "european_aqi,pm10,pm2_5,nitrogen_dioxide,ozone",
        "timezone": "Europe/London",
    }
    resp = requests.get(config.AIR_QUALITY_API_URL, params=params, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    current = data["current"]

    aqi = current.get("european_aqi")
    level, colour = get_aqi_level(aqi)

    return {
        "aqi": aqi,
        "level": level,
        "colour": colour,
        "pm2_5": current.get("pm2_5"),
        "pm10": current.get("pm10"),
        "no2": current.get("nitrogen_dioxide"),
        "ozone": current.get("ozone"),
        "time": current.get("time", ""),
    }
