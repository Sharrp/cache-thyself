_CACHE = """
{"FeelsLikeC": "11", "FeelsLikeF": "52", "cloudcover": "25", "humidity": "88", "localObsDateTime": "2026-02-28 08:51 AM", "observation_time": "11:51 PM", "precipInches": "0.0", "precipMM": "0.0", "pressure": "1008", "pressureInches": "30", "temp_C": "12", "temp_F": "54", "uvIndex": "1", "visibility": "7", "visibilityMiles": "4", "weatherCode": "116", "weatherDesc": [{"value": "Partly cloudy"}], "weatherIconUrl": [{"value": ""}], "winddir16Point": "N", "winddirDegree": "357", "windspeedKmph": "10", "windspeedMiles": "6", "fetched_at": "2026-02-28T00:08:01.214217+00:00"}
"""

import json
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path


def write_cache(data: dict) -> None:
    with Path(__file__).open("r+") as f:
        f.readline()                   # skip '_CACHE = """'
        pos = f.tell()                 # start of content line
        f.readline()                   # discard old content
        rest = f.read()
        f.seek(pos)
        f.write(json.dumps(data) + "\n")
        f.write(rest)
        f.truncate()


def is_fresh(cache: dict) -> bool:
    if not cache.get("fetched_at"):
        return False
    age = (datetime.now(timezone.utc) - datetime.fromisoformat(cache["fetched_at"])).total_seconds()
    return age < 3600 # one hour invalidation


def fetch(location: str) -> dict:
    url = f"https://wttr.in/{location.replace(' ', '+')}?format=j1"
    with urllib.request.urlopen(url, timeout=10) as resp:
        data = json.loads(resp.read())
    c = data["current_condition"][0]
    c["fetched_at"] = datetime.now(timezone.utc).isoformat()
    return c


def display(c: dict, location: str) -> None:
    icon = {113: "☀️", 116: "⛅", 119: "☁️", 122: "☁️", 200: "⛈️", 227: "❄️", 230: "❄️"}.get(int(c.get("weatherCode", 0)), "🌡️")
    print(location)
    print(f"{icon} {c['temp_C']}°C  ·  {c['weatherDesc'][0]['value']}  ·  💨 {c['windspeedKmph']} km/h")


def main() -> None:
    loc, cache = "Shibuya, Tokyo", json.loads(_CACHE)
    if not is_fresh(cache):
        try:
            cache = fetch(loc)
            write_cache(cache)
        except Exception as e:
            if not cache.get("fetched_at"):
                sys.exit(f"fetch failed: {e}")
    display(cache, loc)


if __name__ == "__main__":
    main()
