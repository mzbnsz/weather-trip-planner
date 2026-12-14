from datetime import date

from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
from requests import RequestException

from app.db import insert_trip, list_trips, delete_trip
from app.schemas import TripCreate
from app.services import get_clothes_advice
from app.weather_client import fetch_daily_forecast, search_city

router = APIRouter()


def load_weather(
    city: str,
    trip_date: date | None = None,
) -> tuple[dict, dict]:
    city = city.strip()

    if len(city) < 2:
        raise HTTPException(
            status_code=400,
            detail="Введи название города из двух или более символов",
        )

    try:
        cities = search_city(city)

        if not cities:
            raise HTTPException(status_code=404, detail="Город не найден")

        location = cities[0]
        daily = fetch_daily_forecast(
            location["latitude"],
            location["longitude"],
            forecast_days=16 if trip_date is not None else 1,
        )
    except RequestException as error:
        raise HTTPException(
            status_code=502,
            detail="Не удалось получить данные от Open-Meteo",
        ) from error

    dates = daily["time"]
    day_index = 0

    if trip_date is not None:
        requested_date = trip_date.isoformat()

        if requested_date not in dates:
            raise HTTPException(
                status_code=422,
                detail="На указанную дату прогноз недоступен.",
            )

        day_index = dates.index(requested_date)

    temperature = daily["temperature_2m_max"][day_index]
    wind_speed = daily["wind_speed_10m_max"][day_index]

    if temperature is None or wind_speed is None:
        raise HTTPException(
            status_code=502,
            detail="Open-Meteo не вернул температуру или ветер на эту дату.",
        )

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
    _, weather = load_weather(city)
    return weather


@router.post("/trips", status_code=201)
def create_trip(data: TripCreate):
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
    trip_id = insert_trip(trip)
    return {"id": trip_id, **trip}


@router.get("/trips")
def get_trips():
    return list_trips()


@router.get("/trips/export")
def export_trips():
    return JSONResponse(
        content=list_trips(),
        headers={
            "Content-Disposition": 'attachment; filename="trips.json"',
        },
    )

@router.delete("/trips/{trip_id}")
def remove_trip(trip_id: int):
    if not delete_trip(trip_id):
        raise HTTPException(status_code=404, detail="Поездка не найдена")

    return {"id": trip_id, "deleted": True}