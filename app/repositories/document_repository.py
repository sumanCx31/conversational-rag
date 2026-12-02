from datetime import datetime, timezone
from typing import Any
from pymongo.database import Database


class DocumentRepository:
    def __init__(self, db: Database):
        self.collection = db["documents"]

    def create_document(
        self,
        document_id: str,
        filename: str,
        file_type: str,
        chunk_strategy: str,
        chunk_count: int,
    ):
        record={
            "document_id": document_id,
            "filename": filename,
            "file_type": file_type,
            "chunk_strategy": chunk_strategy,
            "chunk_count": chunk_count,
            "created_at": datetime.now(timezone.utc),
        }
        self.collection.insert_one(record)
        return record

    def get_by_id(self, document_id: str):
        return self.collection.find_one({"document_id": document_id}, {"_id": 0})

    def list_documents(self, limit: int = 50):
        cursor = self.collection.find({}, {"_id": 0}).sort("created_at", -1).limit(limit)
        return list(cursor)