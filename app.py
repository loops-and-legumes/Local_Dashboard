import streamlit as st
from datetime import datetime

import config
from data_sources.weather import fetch_current_weather, fetch_forecast
from data_sources.planning import fetch_planning_applications
from data_sources.news import fetch_local_news
from data_sources.events import fetch_local_events
from data_sources.air_quality import fetch_air_quality

st.set_page_config(
    page_title=f"{config.POSTCODE} Local Dashboard",
    page_icon="📍",
    layout="wide",
)


# --- Cached data functions (must be defined before use) ---
@st.cache_data(ttl=config.WEATHER_CACHE_TTL)
def _fetch_weather_cached():
    return fetch_current_weather()


@st.cache_data(ttl=config.WEATHER_CACHE_TTL)
def _fetch_forecast_cached():
    return fetch_forecast()


@st.cache_data(ttl=config.AIR_QUALITY_CACHE_TTL)
def _fetch_air_quality_cached():
    return fetch_air_quality()


@st.cache_data(ttl=config.PLANNING_CACHE_TTL)
def _fetch_planning_cached():
    return fetch_planning_applications()


@st.cache_data(ttl=config.EVENTS_CACHE_TTL)
def _fetch_events_cached():
    return fetch_local_events()


@st.cache_data(ttl=config.NEWS_CACHE_TTL)
def _fetch_news_cached():
    return fetch_local_news()


# --- Sidebar ---
with st.sidebar:
    st.title(f"📍 {config.POSTCODE}")
    st.caption(config.LOCATION_NAME)
    st.divider()
    if st.button("🔄 Refresh All Data"):
        st.cache_data.clear()
        st.rerun()
    st.caption(f"Last refreshed: {datetime.now().strftime('%H:%M:%S %d %b %Y')}")

# --- Title ---
st.title(f"Local Dashboard — {config.POSTCODE}")
st.caption(config.LOCATION_NAME)

# =============================================
# Row 1: Weather & Air Quality
# =============================================
col_weather, col_air = st.columns([3, 1])

with col_weather:
    st.header("🌤️ Weather")
    try:
        current = _fetch_weather_cached()
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Temperature", f"{current['temperature']}°C", f"Feels like {current['feels_like']}°C")
        c2.metric("Humidity", f"{current['humidity']}%")
        c3.metric("Wind", f"{current['wind_speed']} mph")
        c4.metric("Precipitation", f"{current['precipitation']} mm")
        st.write(f"**{current['icon']} {current['description']}**")

        st.subheader("7-Day Forecast")
        forecast_df = _fetch_forecast_cached()
        st.dataframe(forecast_df, use_container_width=True, hide_index=True)

    except Exception as e:
        st.error(f"Could not load weather data: {e}")

with col_air:
    st.header("🌬️ Air Quality")
    try:
        aq = _fetch_air_quality_cached()
        aqi_val = aq["aqi"] if aq["aqi"] is not None else "N/A"
        st.markdown(
            f"<div style='text-align:center; padding:20px; background-color:{aq['colour']}20; "
            f"border-left: 4px solid {aq['colour']}; border-radius: 5px;'>"
            f"<h1 style='color:{aq['colour']}; margin:0;'>{aqi_val}</h1>"
            f"<p style='margin:0; font-weight:bold;'>{aq['level']}</p>"
            f"<p style='margin:0; font-size:0.8em;'>European AQI</p>"
            f"</div>",
            unsafe_allow_html=True,
        )
        st.markdown("")
        st.caption(f"PM2.5: {aq['pm2_5']} µg/m³")
        st.caption(f"PM10: {aq['pm10']} µg/m³")
        st.caption(f"NO₂: {aq['no2']} µg/m³")
        st.caption(f"Ozone: {aq['ozone']} µg/m³")
    except Exception as e:
        st.error(f"Could not load air quality data: {e}")

st.divider()

# =============================================
# Row 2: Planning Applications
# =============================================
st.header("🏗️ Recent Planning Applications")
try:
    planning_df = _fetch_planning_cached()
    if "Link" in planning_df.columns:
        st.dataframe(
            planning_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Link": st.column_config.LinkColumn("Link", display_text="View"),
            },
        )
    else:
        st.dataframe(planning_df, use_container_width=True, hide_index=True)
except Exception as e:
    st.error(f"Could not load planning applications: {e}")
    st.markdown(
        f"[Search the planning portal directly]({config.PLANNING_BASE_URL})"
    )

st.divider()

# =============================================
# Row 3: Events & News
# =============================================
col_events, col_news = st.columns(2)

with col_events:
    st.header("🎭 Local Events")
    try:
        events = _fetch_events_cached()
        if not events:
            st.info("No upcoming events found.")
        for event in events:
            with st.container():
                if event.get("link"):
                    st.markdown(f"**[{event['name']}]({event['link']})**")
                else:
                    st.markdown(f"**{event['name']}**")
                if event.get("date"):
                    st.caption(f"📅 {event['date']}")
                if event.get("description"):
                    st.caption(event["description"])
                st.markdown("---")
    except Exception as e:
        st.error(f"Could not load events: {e}")

with col_news:
    st.header("📰 Local News")
    try:
        articles = _fetch_news_cached()
        if not articles:
            st.info("No news articles found.")
        for article in articles:
            with st.container():
                st.markdown(f"**[{article['title']}]({article['link']})**")
                details = []
                if article.get("published"):
                    details.append(article["published"])
                if article.get("source"):
                    details.append(article["source"])
                if details:
                    st.caption(" | ".join(details))
                st.markdown("---")
    except Exception as e:
        st.error(f"Could not load news: {e}")
