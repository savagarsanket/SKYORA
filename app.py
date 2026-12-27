
# ============================================================
# SKYORA - Weather Intelligence Platform
# Member 1: Flask Backend and Live Weather Integration
# ============================================================

from flask import Flask, jsonify, request
import requests

app = Flask(__name__)

# ------------------------------------------------------------
# API CONFIGURATION
# ------------------------------------------------------------

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"

REQUEST_TIMEOUT = 15


class WeatherServiceError(Exception):
    """Raised when the external weather service returns invalid data."""
    pass

# ------------------------------------------------------------
# WEATHER CODE DESCRIPTIONS
# ------------------------------------------------------------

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
    71: "Slight snowfall",
    73: "Moderate snowfall",
    75: "Heavy snowfall",
    77: "Snow grains",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    85: "Slight snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail"
}


# ------------------------------------------------------------
# COMMON HELPER FUNCTIONS
# ------------------------------------------------------------

def error_response(message, status_code):
    """Return a consistent JSON error response."""

    return jsonify({
        "success": False,
        "error": message
    }), status_code


def get_weather_description(code):
    """Convert a WMO weather code into readable text."""

    return WEATHER_CODES.get(code, "Unknown weather condition")


def validate_coordinates(latitude, longitude):
    """Validate and convert latitude and longitude."""

    try:
        latitude = float(latitude)
        longitude = float(longitude)

    except (ValueError, TypeError):
        raise ValueError("Latitude and longitude must be valid numbers.")

    if not (-90 <= latitude <= 90):
        raise ValueError("Latitude must be between -90 and 90.")

    if not (-180 <= longitude <= 180):
        raise ValueError("Longitude must be between -180 and 180.")

    return latitude, longitude


def fetch_weather_data(latitude, longitude):
    """
    Fetch current weather and seven-day forecast.

    Raises:
        requests.Timeout: If the API request times out.
        requests.RequestException: If the API request fails.
        WeatherServiceError: If the API returns invalid or incomplete data.
    """

    response = requests.get(
        WEATHER_URL,
        params={
            "latitude": latitude,
            "longitude": longitude,
            "current": [
                "temperature_2m",
                "relative_humidity_2m",
                "apparent_temperature",
                "is_day",
                "precipitation",
                "rain",
                "weather_code",
                "cloud_cover",
                "wind_speed_10m",
                "wind_direction_10m"
            ],
            "daily": [
                "weather_code",
                "temperature_2m_max",
                "temperature_2m_min",
                "precipitation_sum",
                "wind_speed_10m_max",
                "sunrise",
                "sunset"
            ],
            "timezone": "auto",
            "forecast_days": 7
        },
        timeout=REQUEST_TIMEOUT
    )

    response.raise_for_status()

    try:
        data = response.json()
    except ValueError as error:
        raise WeatherServiceError(
            "Weather service returned invalid JSON."
        ) from error

    if not isinstance(data, dict):
        raise WeatherServiceError("Invalid weather response.")

    current = data.get("current")
    daily = data.get("daily")

    if not isinstance(current, dict) or not isinstance(daily, dict):
        raise WeatherServiceError("Weather data is incomplete.")

    if "weather_code" not in current:
        raise WeatherServiceError("Current weather code is missing.")

    daily_codes = daily.get("weather_code")

    if not isinstance(daily_codes, list) or len(daily_codes) != 7:
        raise WeatherServiceError(
            "Seven-day forecast data is incomplete."
        )

    current["weather_description"] = get_weather_description(
        current["weather_code"]
    )

    daily["weather_description"] = [
        get_weather_description(code)
        for code in daily_codes
    ]

    return data


# ------------------------------------------------------------
# 1. HEALTH CHECK
# ------------------------------------------------------------

@app.route("/api/health", methods=["GET"])
def health_check():

    return jsonify({
        "success": True,
        "message": "SKYORA backend is running!",
        "application": "SKYORA"
    })


# ------------------------------------------------------------
# 2. CITY SEARCH
# ------------------------------------------------------------


@app.route("/api/search", methods=["GET"])
def search_city():

    # Get and validate the city name.
    city = request.args.get("city", "").strip()

    if not city:
        return error_response("Please provide a city name.", 400)

    try:
        # Request matching locations from Open-Meteo.
        response = requests.get(
            GEOCODING_URL,
            params={
                "name": city,
                "count": 5,
                "language": "en",
                "format": "json"
            },
            timeout=REQUEST_TIMEOUT
        )

        response.raise_for_status()

        # Parse the external API response.
        try:
            data = response.json()
        except ValueError as error:
            raise ValueError("Invalid JSON response.") from error

        # Validate the main response structure.
        if not isinstance(data, dict):
            raise ValueError("Invalid city search response.")

        raw_results = data.get("results", [])

        if raw_results is None:
            raw_results = []

        if not isinstance(raw_results, list):
            raise ValueError("Invalid city search results.")

        results = []

        # Validate each location record.
        for place in raw_results:

            if not isinstance(place, dict):
                continue

            name = place.get("name")
            latitude = place.get("latitude")
            longitude = place.get("longitude")

            # A valid location needs a name and coordinates.
            if not isinstance(name, str) or not name.strip():
                continue

            try:
                latitude, longitude = validate_coordinates(
                    latitude,
                    longitude
                )
            except ValueError:
                continue

            # Add only validated location records.
            results.append({
                "id": place.get("id"),
                "name": name.strip(),
                "admin1": place.get("admin1"),
                "country": place.get("country"),
                "latitude": latitude,
                "longitude": longitude,
                "timezone": place.get("timezone"),
                "elevation": place.get("elevation")
            })

        return jsonify({
            "success": True,
            "count": len(results),
            "results": results
        })

    except requests.Timeout:
        return error_response(
            "City search timed out. Please try again.",
            504
        )

    except requests.RequestException:
        return error_response(
            "Unable to connect to the city search service.",
            502
        )

    except ValueError:
        return error_response(
            "The city search service returned invalid data.",
            502
        )



# ------------------------------------------------------------
# 3. CURRENT WEATHER AND SEVEN-DAY FORECAST
# ------------------------------------------------------------

@app.route("/api/weather", methods=["GET"])
def get_weather():

    latitude = request.args.get("latitude")
    longitude = request.args.get("longitude")

    if latitude is None or longitude is None:
        return error_response(
            "Latitude and longitude are required.",
            400
        )

    try:
        latitude, longitude = validate_coordinates(
            latitude,
            longitude
        )

        data = fetch_weather_data(latitude, longitude)

        return jsonify({
            "success": True,

            "location": {
                "latitude": data.get("latitude"),
                "longitude": data.get("longitude"),
                "timezone": data.get("timezone")
            },

            "current": data["current"],
            "daily": data["daily"]
        })

    except ValueError as error:
     return error_response(str(error), 400)

    except WeatherServiceError:
     return error_response(
        "The weather service returned invalid or incomplete data.",
        502
    )

    except requests.Timeout:
        return error_response(
            "Weather request timed out. Please try again.",
            504
        )

    except requests.RequestException:
        return error_response(
            "Unable to retrieve weather data.",
            502
        )

    except (TypeError, KeyError):
        return error_response(
            "The weather service returned invalid data.",
            502
        )


# ------------------------------------------------------------
# 4. WEATHER FOR A SELECTED LOCATION
# ------------------------------------------------------------

@app.route("/api/weather/location", methods=["POST"])
def get_weather_for_location():

    # Read the selected location sent by the frontend.
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return error_response(
            "A valid JSON request body is required.",
            400
        )

    location = data.get("location")

    if not isinstance(location, dict):
        return error_response(
            "Location details are required.",
            400
        )

    latitude = location.get("latitude")
    longitude = location.get("longitude")

    if latitude is None or longitude is None:
        return error_response(
            "Selected location must contain latitude and longitude.",
            400
        )

    name = location.get("name")

    if not isinstance(name, str) or not name.strip():
        return error_response(
            "Selected location must have a name.",
            400
        )

    try:
        latitude, longitude = validate_coordinates(
            latitude,
            longitude
        )

        weather_data = fetch_weather_data(latitude, longitude)

        return jsonify({
            "success": True,

            "location": {
                "id": location.get("id"),
                "name": name.strip(),
                "admin1": location.get("admin1"),
                "country": location.get("country"),
                "latitude": weather_data.get("latitude"),
                "longitude": weather_data.get("longitude"),
                "timezone": weather_data.get("timezone"),
                "elevation": location.get("elevation")
            },

            "current": weather_data["current"],
            "daily": weather_data["daily"]
        })

    except ValueError as error:
        return error_response(str(error), 400)

    except requests.Timeout:
        return error_response(
            "Weather request timed out. Please try again.",
            504
        )

    except requests.RequestException:
        return error_response(
            "Unable to retrieve weather data.",
            502
        )

    except (TypeError, KeyError):
        return error_response(
            "The weather service returned invalid data.",
            502
        )


# ------------------------------------------------------------
# START FLASK SERVER
# ------------------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True)
