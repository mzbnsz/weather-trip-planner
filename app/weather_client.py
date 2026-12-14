import requests

FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

def fetch_daily_forecast(latitude: float, longitude: float, forecast_days: int = 1) -> dict:
    # Запрашиваем дневной максимум температуры и ветра по координатам.
    # По умолчанию берём один день в местном часовом поясе.
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "daily": "temperature_2m_max,wind_speed_10m_max",
        "timezone": "auto",
        "forecast_days": forecast_days,
    }

    # Отправляем запрос с тайм-аутом и проверяем HTTP-статус.
    response = requests.get(FORECAST_URL, params=params, timeout=10)
    response.raise_for_status()

    # Разбираем JSON и возвращаем только блок дневного прогноза.
    return response.json()['daily']

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"


def search_city(city: str) -> list[dict]:
    # Ищем по названию до пяти мест с координатами.
    # Просим вернуть названия на русском, если доступен перевод.
    response = requests.get(
        GEOCODING_URL,
        params={"name": city.strip(), "count": 5, "language": "ru"},
        timeout=10,
    )
    response.raise_for_status()

    # Если ключа results нет, возвращаем пустой список.
    return response.json().get("results", [])