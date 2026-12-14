from datetime import date

from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
from requests import RequestException

from app.db import insert_trip, list_trips, delete_trip
from app.schemas import TripCreate
from app.services import get_clothes_advice
from app.weather_client import fetch_daily_forecast, search_city

# Собираем маршруты, которые main.py подключает к приложению.
router = APIRouter()


def load_weather(
    city: str,
    trip_date: date | None = None,
) -> tuple[dict, dict]:
    # Убираем пробелы по краям и проверяем длину названия.
    city = city.strip()

    if len(city) < 2:
        raise HTTPException(
            status_code=400,
            detail="Введи название города из двух или более символов",
        )

    try:
        # Ищем город по названию. Если совпадений нет, возвращаем 404.
        cities = search_city(city)

        if not cities:
            raise HTTPException(status_code=404, detail="Город не найден")

        # Берём первый результат и запрашиваем прогноз по его координатам.
        # Если пользователь указал дату, запрашиваем прогноз на 16 дней.
        location = cities[0]
        daily = fetch_daily_forecast(
            location["latitude"],
            location["longitude"],
            forecast_days=16 if trip_date is not None else 1,
        )
    except RequestException as error:
        # При ошибке запроса к Open-Meteo возвращаем клиенту 502.
        raise HTTPException(
            status_code=502,
            detail="Не удалось получить данные от Open-Meteo",
        ) from error

    # Если дата не указана, берём первый день прогноза.
    dates = daily["time"]
    day_index = 0

    if trip_date is not None:
        # Превращаем дату в строку ГГГГ-ММ-ДД и ищем её в прогнозе.
        requested_date = trip_date.isoformat()

        if requested_date not in dates:
            raise HTTPException(
                status_code=422,
                detail="На указанную дату прогноз недоступен.",
            )

        day_index = dates.index(requested_date)

    # Один индекс связывает дату, температуру и ветер за нужный день.
    temperature = daily["temperature_2m_max"][day_index]
    wind_speed = daily["wind_speed_10m_max"][day_index]

    if temperature is None or wind_speed is None:
        raise HTTPException(
            status_code=502,
            detail="Open-Meteo не вернул температуру или ветер на эту дату.",
        )

    # Собираем ответ с погодой и советом. Координаты остаются в location.
    weather = {
        "city": location["name"],
        "country": location.get("country"),
        "region": location.get("admin1"),
        "date": dates[day_index],
        "temperature_max_c": temperature,
        "wind_speed_max_kmh": wind_speed,
        "clothing_advice": get_clothes_advice(temperature, wind_speed),
    }
    return location, weather


@router.get("/weather")
def get_weather(city: str):
    # Для просмотра прогноза используем только словарь weather.
    _, weather = load_weather(city)
    return weather


@router.post("/trips", status_code=201)
def create_trip(data: TripCreate):
    # Для записи поездки берём прогноз и координаты города.
    location, weather = load_weather(data.city, data.trip_date)

    trip = {
        "destination": weather["city"],
        "latitude": location["latitude"],
        "longitude": location["longitude"],
        "trip_date": weather["date"],
        "note": data.note,
        "temperature_max_c": weather["temperature_max_c"],
        "wind_speed_max_kmh": weather["wind_speed_max_kmh"],
        "clothing_advice": weather["clothing_advice"],
    }

    # Сохраняем поездку в SQLite и добавляем её ID в ответ.
    trip_id = insert_trip(trip)
    return {"id": trip_id, **trip}


@router.get("/trips")
def get_trips():
    # Читаем сохранённые поездки из SQLite для истории на сайте.
    return list_trips()


@router.get("/trips/export")
def export_trips():
    # Отдаём историю как JSON. Заголовок предлагает скачать её как файл.
    return JSONResponse(
        content=list_trips(),
        headers={
            "Content-Disposition": 'attachment; filename="trips.json"',
        },
    )


@router.delete("/trips/{trip_id}")
def remove_trip(trip_id: int):
    # Удаляем поездку по ID. Если такой записи нет, возвращаем 404.
    if not delete_trip(trip_id):
        raise HTTPException(status_code=404, detail="Поездка не найдена")

    return {"id": trip_id, "deleted": True}