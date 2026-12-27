
# ============================================================
# SKYORA - Automated Backend Tests
# Member 1: Flask Backend
# ============================================================

import unittest
import requests
from unittest.mock import patch, Mock

from app import app


class SKYORATestCase(unittest.TestCase):

    def setUp(self):
        """Prepare a Flask test client before each test."""

        app.config["TESTING"] = True
        self.client = app.test_client()

    def mock_weather_response(self):
        """Create sample Open-Meteo weather data."""

        return {
            "latitude": 22.319859,
            "longitude": 73.247154,
            "timezone": "Asia/Kolkata",

            "current": {
                "temperature_2m": 24.3,
                "relative_humidity_2m": 27,
                "apparent_temperature": 21.6,
                "is_day": 1,
                "precipitation": 0.0,
                "rain": 0.0,
                "weather_code": 0,
                "cloud_cover": 0,
                "wind_speed_10m": 9.3,
                "wind_direction_10m": 320
            },

            "daily": {
                "weather_code": [0, 1, 2, 3, 45, 61, 95],
                "temperature_2m_max": [25, 26, 27, 28, 29, 30, 31],
                "temperature_2m_min": [14, 15, 16, 17, 18, 19, 20],
                "precipitation_sum": [0, 0, 0, 0, 1, 2, 3],
                "wind_speed_10m_max": [10, 11, 12, 13, 14, 15, 16],
                "sunrise": [
                    "2026-12-27T07:14",
                    "2026-12-28T07:15",
                    "2026-12-29T07:15",
                    "2026-12-30T07:15",
                    "2026-12-31T07:16",
                    "2027-01-01T07:16",
                    "2027-01-02T07:16"
                ],
                "sunset": [
                    "2026-12-27T18:01",
                    "2026-12-28T18:01",
                    "2026-12-29T18:02",
                    "2026-12-30T18:02",
                    "2026-12-31T18:03",
                    "2027-01-01T18:04",
                    "2027-01-02T18:04"
                ],
                "time": [
                    "2026-12-27",
                    "2026-12-28",
                    "2026-12-29",
                    "2026-12-30",
                    "2026-12-31",
                    "2027-01-01",
                    "2027-01-02"
                ]
            }
        }

    def make_mock_response(self, data):
        """Create a mock HTTP response."""

        response = Mock()
        response.json.return_value = data
        response.raise_for_status.return_value = None

        return response

    # --------------------------------------------------------
    # TEST 1: HEALTH CHECK
    # --------------------------------------------------------

    def test_health_check(self):

        response = self.client.get("/api/health")
        data = response.get_json()

        self.assertEqual(response.status_code, 200)
        self.assertTrue(data["success"])
        self.assertEqual(data["application"], "SKYORA")

    # --------------------------------------------------------
    # TEST 2: CITY SEARCH
    # --------------------------------------------------------

    @patch("app.requests.get")
    def test_city_search(self, mock_get):

        mock_get.return_value = self.make_mock_response({
            "results": [
                {
                    "id": 1253573,
                    "name": "Vadodara",
                    "admin1": "Gujarat",
                    "country": "India",
                    "latitude": 22.29941,
                    "longitude": 73.20812,
                    "timezone": "Asia/Kolkata",
                    "elevation": 46
                }
            ]
        })

        response = self.client.get("/api/search?city=Vadodara")
        data = response.get_json()

        self.assertEqual(response.status_code, 200)
        self.assertTrue(data["success"])
        self.assertEqual(data["count"], 1)
        self.assertEqual(data["results"][0]["name"], "Vadodara")

    # --------------------------------------------------------
    # TEST 3: WEATHER API
    # --------------------------------------------------------

    @patch("app.requests.get")
    def test_weather_endpoint(self, mock_get):

        mock_get.return_value = self.make_mock_response(
            self.mock_weather_response()
        )

        response = self.client.get(
            "/api/weather?latitude=22.30&longitude=73.18"
        )

        data = response.get_json()

        self.assertEqual(response.status_code, 200)
        self.assertTrue(data["success"])
        self.assertEqual(
            data["current"]["weather_description"],
            "Clear sky"
        )
        self.assertEqual(len(data["daily"]["time"]), 7)
        self.assertEqual(len(data["daily"]["weather_description"]), 7)

    # --------------------------------------------------------
    # TEST 4: INVALID COORDINATES
    # --------------------------------------------------------

    def test_invalid_coordinates(self):

        response = self.client.get(
            "/api/weather?latitude=abc&longitude=73.18"
        )

        data = response.get_json()

        self.assertEqual(response.status_code, 400)
        self.assertFalse(data["success"])

    # --------------------------------------------------------
    # TEST 5: SELECTED LOCATION
    # --------------------------------------------------------

    @patch("app.requests.get")
    def test_selected_location(self, mock_get):

        mock_get.return_value = self.make_mock_response(
            self.mock_weather_response()
        )

        response = self.client.post(
            "/api/weather/location",
            json={
                "location": {
                    "id": 1253573,
                    "name": "Vadodara",
                    "admin1": "Gujarat",
                    "country": "India",
                    "latitude": 22.29941,
                    "longitude": 73.20812,
                    "timezone": "Asia/Kolkata",
                    "elevation": 46
                }
            }
        )

        data = response.get_json()

        self.assertEqual(response.status_code, 200)
        self.assertTrue(data["success"])
        self.assertEqual(data["location"]["name"], "Vadodara")
        self.assertEqual(data["location"]["country"], "India")
        self.assertEqual(len(data["daily"]["time"]), 7)

    # --------------------------------------------------------
    # TEST 6: INVALID SELECTED LOCATION
    # --------------------------------------------------------

    def test_invalid_selected_location(self):

        response = self.client.post(
            "/api/weather/location",
            json={"location": {}}
        )

        data = response.get_json()

        self.assertEqual(response.status_code, 400)
        self.assertFalse(data["success"])


    # --------------------------------------------------------
    # TEST 7: INCOMPLETE WEATHER RESPONSE
    # --------------------------------------------------------

    @patch("app.requests.get")
    def test_incomplete_weather_response(self, mock_get):

        mock_response = self.make_mock_response({
            "current": {},
            "daily": {}
        })

        mock_get.return_value = mock_response

        response = self.client.get(
            "/api/weather?latitude=22.30&longitude=73.18"
        )

        self.assertEqual(response.status_code, 502)
        self.assertFalse(response.get_json()["success"])


    # --------------------------------------------------------
    # TEST 8: WEATHER API TIMEOUT
    # --------------------------------------------------------

    @patch("app.requests.get")
    def test_weather_api_timeout(self, mock_get):

        mock_get.side_effect = requests.Timeout

        response = self.client.get(
            "/api/weather?latitude=22.30&longitude=73.18"
        )

        self.assertEqual(response.status_code, 504)
        self.assertFalse(response.get_json()["success"])


    # --------------------------------------------------------
    # TEST 9: WEATHER API CONNECTION FAILURE
    # --------------------------------------------------------

    @patch("app.requests.get")
    def test_weather_api_connection_failure(self, mock_get):

        mock_get.side_effect = requests.ConnectionError

        response = self.client.get(
            "/api/weather?latitude=22.30&longitude=73.18"
        )

        self.assertEqual(response.status_code, 502)
        self.assertFalse(response.get_json()["success"])


    # TEST 10: CITY SEARCH TIMEOUT

    @patch("app.requests.get")
    def test_city_search_timeout(self, mock_get):

        mock_get.side_effect = requests.Timeout

        response = self.client.get("/api/search?city=Vadodara")

        self.assertEqual(response.status_code, 504)
        self.assertFalse(response.get_json()["success"])


    # TEST 11: CITY SEARCH CONNECTION FAILURE

    @patch("app.requests.get")
    def test_city_search_connection_failure(self, mock_get):

        mock_get.side_effect = requests.ConnectionError

        response = self.client.get("/api/search?city=Vadodara")

        self.assertEqual(response.status_code, 502)
        self.assertFalse(response.get_json()["success"])


    # TEST 12: INVALID CITY SEARCH RESPONSE

    @patch("app.requests.get")
    def test_city_search_invalid_response(self, mock_get):

        mock_response = Mock()
        mock_response.raise_for_status.return_value = None
        mock_response.json.side_effect = ValueError("Invalid JSON")

        mock_get.return_value = mock_response

        response = self.client.get("/api/search?city=Vadodara")

        self.assertEqual(response.status_code, 502)
        self.assertFalse(response.get_json()["success"])



    # TEST 13: INVALID RESULTS STRUCTURE

    @patch("app.requests.get")
    def test_city_search_invalid_results_structure(self, mock_get):

        mock_response = self.make_mock_response({
            "results": "invalid"
        })

        mock_get.return_value = mock_response

        response = self.client.get("/api/search?city=Vadodara")

        self.assertEqual(response.status_code, 502)
        self.assertFalse(response.get_json()["success"])


    # TEST 14: INVALID LOCATION RECORDS ARE FILTERED

    @patch("app.requests.get")
    def test_city_search_filters_invalid_locations(self, mock_get):

        mock_response = self.make_mock_response({
            "results": [
                {
                    "id": 1,
                    "name": "Vadodara",
                    "latitude": 22.30,
                    "longitude": 73.18
                },
                {
                    "id": 2,
                    "name": "Invalid Place",
                    "latitude": 200,
                    "longitude": 73.18
                },
                "invalid record"
            ]
        })

        mock_get.return_value = mock_response

        response = self.client.get("/api/search?city=Vadodara")

        result = response.get_json()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["results"][0]["name"], "Vadodara")


# ------------------------------------------------------------
# RUN TESTS
# ------------------------------------------------------------

if __name__ == "__main__":
    unittest.main()
