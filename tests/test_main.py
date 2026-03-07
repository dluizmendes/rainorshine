import unittest
from unittest.mock import patch

from fastapi import HTTPException

import main


class MockResponse:
    def __init__(self, payload):
        self._payload = payload

    def json(self):
        return self._payload


class ModeRouteTests(unittest.TestCase):
    def setUp(self):
        self.api_key_patcher = patch("main.load_api_key", return_value="test-api-key")
        self.api_key_patcher.start()

    def tearDown(self):
        self.api_key_patcher.stop()

    def test_invalid_mode_raises_400(self):
        with self.assertRaises(HTTPException) as ctx:
            main.mode("snow", "London")
        self.assertEqual(ctx.exception.status_code, 400)

    @patch("main.requests.get")
    def test_rain_mode_returns_201_when_rain_above_15(self, mock_get):
        mock_get.return_value = MockResponse(
            {
                "forecast": {
                    "forecastday": [
                        {"day": {"daily_chance_of_rain": 80, "uv": 2}}
                    ]
                }
            }
        )

        response = main.mode("rain", "London")

        self.assertEqual(response.status_code, 201)

    @patch("main.requests.get")
    def test_rain_mode_returns_200_when_rain_15_or_less(self, mock_get):
        mock_get.return_value = MockResponse(
            {
                "forecast": {
                    "forecastday": [
                        {"day": {"daily_chance_of_rain": 10, "uv": 2}}
                    ]
                }
            }
        )

        response = main.mode("rain", "London")

        self.assertEqual(response.status_code, 200)

    @patch("main.requests.get")
    def test_shine_mode_returns_payload_when_uv_above_3(self, mock_get):
        mock_get.return_value = MockResponse(
            {
                "forecast": {
                    "forecastday": [
                        {"day": {"daily_chance_of_rain": 0, "uv": 7}}
                    ]
                }
            }
        )

        response = main.mode("shine", "London")

        self.assertIsInstance(response, dict)
        self.assertEqual(response["uv_index"], 7.0)

    @patch("main.requests.get")
    def test_shine_mode_returns_204_response_when_uv_3_or_less(self, mock_get):
        mock_get.return_value = MockResponse(
            {
                "forecast": {
                    "forecastday": [
                        {"day": {"daily_chance_of_rain": 0, "uv": 2}}
                    ]
                }
            }
        )

        response = main.mode("shine", "London")

        self.assertEqual(response.status_code, 204)

    @patch("main.requests.get")
    def test_weather_api_error_is_mapped_to_502(self, mock_get):
        mock_get.return_value = MockResponse(
            {"error": {"message": "No matching location found."}}
        )

        with self.assertRaises(HTTPException) as ctx:
            main.mode("rain", "Atlantis")

        self.assertEqual(ctx.exception.status_code, 502)


if __name__ == "__main__":
    unittest.main()
