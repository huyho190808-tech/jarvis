"""Weather from Open-Meteo. The city comes from your IP address unless you set one."""
import logging, threading
import requests
import config

CODES = {0: "Clear", 1: "Mostly clear", 2: "Partly cloudy", 3: "Overcast", 45: "Fog", 51: "Drizzle", 61: "Rain",
         63: "Rain", 65: "Heavy rain", 71: "Snow", 80: "Showers", 95: "Thunderstorm"}
changed = threading.Event()

def set_city(city: str) -> dict:
    """Change the city of the HUD weather panel. Use "auto" to detect it from the IP address."""
    city = city.strip()
    config.set_setting("city", "" if city.lower() == "auto" else city)
    changed.set()
    return {"ok": True}

def get(url, **params):
    r = requests.get(url, params=params, timeout=8); r.raise_for_status()
    return r.json()

def fetch():
    city = config.settings.get("city")
    if city:
        found = get("https://geocoding-api.open-meteo.com/v1/search", name=city, count=1).get("results")
        if not found:
            return {"city": city, "temp": "--", "text": "City not found", "days": ""}
        p = found[0]; name = p["name"]
    else:
        p = get("https://ipwho.is/"); name = p["city"]
    w = get("https://api.open-meteo.com/v1/forecast", latitude=p["latitude"], longitude=p["longitude"],
            current="temperature_2m,relative_humidity_2m,weather_code", daily="temperature_2m_max",
            forecast_days=4, timezone="auto")
    c, d = w["current"], w["daily"]
    days = "  ".join(f"{day[5:]}: {round(t)}°" for day, t in zip(d["time"][1:], d["temperature_2m_max"][1:]))
    return {"city": name, "temp": f"{round(c['temperature_2m'])}°C", "days": days,
            "text": f"{CODES.get(c['weather_code'], 'Cloudy')} · {c['relative_humidity_2m']}% humidity"}

def loop(show):
    while True:
        changed.clear()
        try:
            show(fetch())
        except Exception as e:
            logging.warning("weather %r", e)
            show({"city": "offline", "temp": "--", "text": "Weather unavailable", "days": ""})
        changed.wait(900)
