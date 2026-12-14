from datetime import date

from pydantic import BaseModel


class TripCreate(BaseModel):
    # Название города обязательно. Если заметку пропустить, она будет пустой.
    city: str
    note: str = ""

    # Можно передать дату в формате ГГГГ-ММ-ДД, пропустить поле или передать null.
    trip_date: date | None = None