import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "trips.db"

def init_db() -> None:
    connection = sqlite3.connect(DB_PATH)

    try:
        connection.execute('''
            CREATE TABLE IF NOT EXISTS trips (
                id INTEGER PRIMARY KEY,
                destination TEXT NOT NULL,
                latitude REAL NOT NULL,
                longitude REAL NOT NULL,
                trip_date TEXT NOT NULL,
                note TEXT NOT NULL DEFAULT '',
                temperature_max_c REAL NOT NULL,
                wind_speed_max_kmh REAL NOT NULL,
                clothing_advice TEXT NOT NULL
                )
        ''')
        connection.commit()
    finally:
        connection.close()



def insert_trip(trip: dict) -> int:
    connection = sqlite3.connect(DB_PATH)

    try:
        cursor = connection.execute(
            """
            INSERT INTO trips (
                destination, latitude, longitude, trip_date, note,
                temperature_max_c, wind_speed_max_kmh, clothing_advice
            )
            VALUES (
                :destination, :latitude, :longitude, :trip_date, :note,
                :temperature_max_c, :wind_speed_max_kmh, :clothing_advice
            )
            """,
            trip,
        )
        connection.commit()
        return cursor.lastrowid
    finally:
        connection.close()

def list_trips() -> list[dict]:
    connection = sqlite3.connect(DB_PATH)

    try:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(
            "SELECT * FROM trips ORDER BY id DESC"
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        connection.close()

def delete_trip(trip_id: int) -> bool:
    connection = sqlite3.connect(DB_PATH)

    try:
        connection.execute("BEGIN IMMEDIATE")

        cursor = connection.execute(
            "DELETE FROM trips WHERE id = ?",
            (trip_id,),
        )

        if cursor.rowcount == 0:
            connection.rollback()
            return False

        remaining_trips = connection.execute(
            "SELECT id FROM trips ORDER BY id"
        ).fetchall()

        for new_id, (old_id,) in enumerate(remaining_trips, start=1):
            if old_id != new_id:
                connection.execute(
                    "UPDATE trips SET id = ? WHERE id = ?",
                    (new_id, old_id),
                )

        connection.commit()
        return True
    except sqlite3.Error:
        connection.rollback()
        raise
    finally:
        connection.close()
