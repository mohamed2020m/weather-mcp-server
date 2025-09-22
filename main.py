import os
import requests
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

load_dotenv()

WEATHER_PROVIDER = os.getenv("WEATHER_PROVIDER", "openweathermap")
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY", "")

if not WEATHER_API_KEY:
    raise ValueError("WEATHER_API_KEY is not set in environment.")

mcp = FastMCP("WeatherServer")

@mcp.tool()
def just_ping() -> str:
    """Simple ping tool to check server status."""
    return "pong"


@mcp.tool()
def get_current_weather(location: str = None, lat: float = None, lon: float = None, units: str = "metric") -> dict:
    """Fetch current weather by city name or coordinates."""
    if WEATHER_PROVIDER != "openweathermap":
        return {"error": f"Unsupported provider {WEATHER_PROVIDER}"}

    base_url = "https://api.openweathermap.org/data/2.5/weather"
    params = {"appid": WEATHER_API_KEY, "units": units}
    if location:
        params["q"] = location
    elif lat is not None and lon is not None:
        params["lat"] = lat
        params["lon"] = lon
    else:
        return {"error": "Must provide either location or lat/lon."}

    resp = requests.get(base_url, params=params, timeout=10)
    if resp.status_code != 200:
        return {"error": f"Weather API error: {resp.status_code} {resp.text}"}

    data = resp.json()
    return {
        "provider": "openweathermap",
        "location_name": data.get("name"),
        "coords": data.get("coord"),
        "temp_c": data["main"]["temp"],
        "temp_f": data["main"]["temp"] * 9/5 + 32,
        "humidity": data["main"]["humidity"],
        "weather_main": data["weather"][0]["main"],
        "weather_description": data["weather"][0]["description"],
        "wind_speed_m_s": data.get("wind", {}).get("speed"),
        "raw": data
    }

@mcp.tool()
def get_forecast(location: str, units: str = "metric") -> dict:
    """Fetch 5-day weather forecast by city name."""
    base_url = "https://api.openweathermap.org/data/2.5/forecast"
    params = {"appid": WEATHER_API_KEY, "units": units, "q": location}
    resp = requests.get(base_url, params=params, timeout=10)
    if resp.status_code != 200:
        return {"error": f"Weather API error: {resp.status_code} {resp.text}"}
    return resp.json()

if __name__ == "__main__":
    mcp.run()
