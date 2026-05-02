from unittest.mock import patch

from src.api_client import get_country_coordinates, get_flights_in_area


def test_get_country_coordinates():
    """Тестируем получение координат Франции"""
    result = get_country_coordinates("France")
    assert result is not None
    assert isinstance(result, list)
    assert len(result) == 4
    assert all(isinstance(x, float) for x in result)


@patch("src.api_client.requests.get")
def test_get_flights_in_area(mock_get):
    """Тестируем получение самолетов с использованием заглушки (mock)"""
    mock_response_data = {
        "states": [
            [
                "icao123",
                "AFL123",
                "Russian Federation",
                1695500000,
                1695500000,
                37.6,
                55.7,
                10000,
                False,
                250,
                0,
                0,
                None,
                10000,
                "1234",
                False,
                0,
            ]
        ]
    }
    mock_get.return_value.json.return_value = mock_response_data
    mock_get.return_value.status_code = 200
    result = get_flights_in_area(55.0, 56.0, 37.0, 38.0)
    assert len(result) == 1
    assert result[0][0] == "icao123"
    assert result[0][1] == "AFL123"
    mock_get.assert_called_once()
