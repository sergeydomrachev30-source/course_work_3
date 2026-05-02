from typing import Any, Dict, List, Optional

import requests


def get_country_coordinates(country: str) -> Optional[List[float]]:
    """Функция принимает название страны, а возвращает координаты её границ"""
    url = "https://nominatim.openstreetmap.org/search"
    params: Dict[str, Any] = {"q": country, "format": "json", "limit": 1}
    headers = {"User-Agent": "MyPythonCourseworkApp/1.0"}
    response = requests.get(url, params=params, headers=headers)
    data = response.json()
    if data:
        bbox = data[0]["boundingbox"]
        return [float(bbox[0]), float(bbox[1]), float(bbox[2]), float(bbox[3])]
    return None


def get_flights_in_area(
    lamin: float, lamax: float, lomin: float, lomax: float
) -> List[List[Any]]:
    """Получает данные о самолетах в указанном прямоугольнике координат"""
    url = "https://opensky-network.org/api/states/all"
    params = {
        "lamin": lamin,
        "lamax": lamax,
        "lomin": lomin,
        "lomax": lomax,
    }
    response = requests.get(url, params=params)
    states = response.json().get("states")
    if states is not None:
        return states
    else:
        return []
