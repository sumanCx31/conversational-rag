
from datetime import datetime, timezone
from typing import Any
from pymongo.database import Database


class BookingRepository:

    def __init__(self, db: Database):
        self.collection = db["interview_bookings"]

    def create_booking(
        self,
        name: str,
        email: str,
        date: str,
        time: str,
        session_id: str | None = None
    ):
        record = {
            "name": name.strip(),
            "email": email.strip().lower(),
            "date": date.strip(),
            "time": time.strip(),
            "session_id": session_id,
            "created_at": datetime.now(timezone.utc)
        }

        result = self.collection.insert_one(record)

        record["_id"] = str(result.inserted_id)

        return record

    def list_bookings(self, limit: int = 50):
        bookings = self.collection.find(
            {},
            {"_id": 0}
        ).sort("created_at", -1).limit(limit)

        return list(bookings)
