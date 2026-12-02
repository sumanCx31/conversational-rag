from pymongo.errors import PyMongoError
from app.db.mongodb import get_database


def init_mongodb() -> None:
    db = get_database()
    db.command("ping")

    documents = db["documents"]
    bookings = db["interview_bookings"]

    documents.create_index("document_id", unique=True)
    documents.create_index("created_at")

    bookings.create_index("email")
    bookings.create_index([("date", 1), ("time", 1)])


if __name__ == "__main__":
    try:
        init_mongodb()
        print("MongoDB connected successfully...")
    except PyMongoError as exc:
        print(f"MongoDB connection failed: {exc}")
        raise
