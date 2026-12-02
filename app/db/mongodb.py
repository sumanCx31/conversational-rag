from functools import lru_cache
from pymongo import MongoClient
from pymongo.database import Database
from app.core.config import get_settings


@lru_cache
def get_mongo_client() -> MongoClient:

    settings = get_settings()
    return MongoClient(settings.MONGODB_URI, serverSelectionTimeoutMS=5000)


def get_database() -> Database:
    settings = get_settings()
    client = get_mongo_client()
    return client[settings.MONGODB_DATABASE]