import json
import sys
from datetime import date
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import urlopen


TIMEOUT_SECONDS = 20
FORECAST_DAYS = 7

WEATHER_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    56: "Light freezing drizzle",
    57: "Dense freezing drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    66: "Light freezing rain",
    67: "Heavy freezing rain",
    71: "Slight snow",
    73: "Moderate snow",
    75: "Heavy snow",
    77: "Snow grains",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    85: "Slight snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail",
}


class WeatherError(Exception):
    """An expected problem while retrieving or interpreting weather data."""


def fetch_json(url):
    try:
        with urlopen(url, timeout=TIMEOUT_SECONDS) as response:
            data = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        raise WeatherError(f"The weather service returned HTTP {exc.code}.") from exc
    except (URLError, TimeoutError) as exc:
        raise WeatherError(f"Could not reach the weather service: {exc.reason if isinstance(exc, URLError) else exc}") from exc
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise WeatherError("The weather service returned an invalid response.") from exc

    if not isinstance(data, dict):
        raise WeatherError("The weather service returned an unexpected response.")
    if data.get("error"):
        raise WeatherError(data.get("reason", "The weather service reported an error."))
    return data


def geocode_location(name):
    query = urlencode({"name": name, "count": 10, "language": "en", "format": "json"})
    data = fetch_json(f"https://geocoding-api.open-meteo.com/v1/search?{query}")
    results = data.get("results", [])
    if not isinstance(results, list):
        raise WeatherError("The location search returned an unexpected response.")
    if not results:
        raise WeatherError(f"No location found for {name!r}. Check the spelling and try again.")
    return results


def describe_location(location):
    parts = [location.get("name", "Unknown location")]
    for field in ("admin1", "country"):
        value = location.get(field)
        if value and value not in parts:
            parts.append(value)
    return ", ".join(parts)


def choose_location(results):
    if len(results) == 1:
        return results[0]

    print("\nMatching locations:")
    for index, result in enumerate(results, start=1):
        print(f"  {index}. {describe_location(result)}")

    while True:
        selection = input(f"Choose a location (1-{len(results)}): ").strip()
        try:
            index = int(selection)
        except ValueError:
            index = 0
        if 1 <= index <= len(results):
            return results[index - 1]
        print(f"Enter a number from 1 to {len(results)}.")


def get_forecast(location):
    parameters = urlencode(
        {
            "latitude": location["latitude"],
            "longitude": location["longitude"],
            "daily": (
                "weather_code,temperature_2m_max,temperature_2m_min,"
                "precipitation_probability_max"
            ),
            "temperature_unit": "celsius",
            "timezone": "auto",
            "forecast_days": FORECAST_DAYS,
        }
    )
    data = fetch_json(f"https://api.open-meteo.com/v1/forecast?{parameters}")
    daily = data.get("daily")
    required_fields = (
        "time",
        "weather_code",
        "temperature_2m_max",
        "temperature_2m_min",
        "precipitation_probability_max",
    )
    if not isinstance(daily, dict) or any(
        not isinstance(daily.get(field), list) or len(daily[field]) < FORECAST_DAYS
        for field in required_fields
    ):
        raise WeatherError("The forecast service returned incomplete daily data.")
    return data


def display_forecast(location, data):
    daily = data["daily"]
    timezone = data.get("timezone", "local time")
    print(f"\n7-day forecast for {describe_location(location)} ({timezone})")
    print("-" * 74)
    print(f"{'Date':<14} {'Conditions':<31} {'High / Low':<17} {'Precip.'}")
    print("-" * 74)

    for index in range(FORECAST_DAYS):
        forecast_date = date.fromisoformat(daily["time"][index])
        date_label = forecast_date.strftime("%a %d %b")
        if index == 0:
            date_label += " (Today)"

        code = daily["weather_code"][index]
        conditions = WEATHER_CODES.get(code, "Unknown conditions")
        high = daily["temperature_2m_max"][index]
        low = daily["temperature_2m_min"][index]
        precipitation = daily["precipitation_probability_max"][index]

        high_label = f"{high:g}°C" if isinstance(high, (int, float)) else "N/A"
        low_label = f"{low:g}°C" if isinstance(low, (int, float)) else "N/A"
        precipitation_label = f"{precipitation}%" if precipitation is not None else "N/A"
        print(
            f"{date_label:<14} {conditions:<31} "
            f"{high_label + ' / ' + low_label:<17} {precipitation_label}"
        )


def main():
    location_name = input("Enter a city or location: ").strip()
    if not location_name:
        raise WeatherError("Please enter a location.")

    location = choose_location(geocode_location(location_name))
    data = get_forecast(location)
    display_forecast(location, data)


if __name__ == "__main__":
    try:
        main()
    except WeatherError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)
