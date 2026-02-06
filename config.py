# BN8 6BJ - Lewes, East Sussex
POSTCODE = "BN8 6BJ"
LATITUDE = 50.88
LONGITUDE = 0.02
LOCATION_NAME = "Lewes, East Sussex"

# Open-Meteo Weather API
WEATHER_API_URL = "https://api.open-meteo.com/v1/forecast"

# Open-Meteo Air Quality API
AIR_QUALITY_API_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"

# Planning portal (Wealden District Council)
PLANNING_BASE_URL = "https://planning.wealden.gov.uk"
PLANNING_DISCLAIMER_URL = f"{PLANNING_BASE_URL}/Disclaimer/Accept?returnUrl=%2F"
PLANNING_SEARCH_URL = f"{PLANNING_BASE_URL}/Search/Results"
PLANNING_ADDRESS_FILTER = "Laughton"

# Visit Lewes events
EVENTS_URL = "https://www.visitlewes.co.uk/whats-on"

# RSS feeds for local news
NEWS_FEEDS = [
    {
        "name": "BBC Sussex",
        "url": "https://feeds.bbci.co.uk/news/england/sussex/rss.xml",
    },
]

# Cache TTLs (seconds)
WEATHER_CACHE_TTL = 1800       # 30 minutes
PLANNING_CACHE_TTL = 3600      # 1 hour
NEWS_CACHE_TTL = 1800          # 30 minutes
EVENTS_CACHE_TTL = 3600        # 1 hour
AIR_QUALITY_CACHE_TTL = 1800   # 30 minutes
