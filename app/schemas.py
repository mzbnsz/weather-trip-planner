from pydantic import BaseModel
from datetime import date

class TripCreate(BaseModel):
    city: str
    note: str = ""
    trip_date: date | None = None
