import uuid
from typing import Any

from app.repositories.document_repository import DocumentRepository
from app.services.chunking import ChunkStrategy, chunk_text
from app.services.extractor import extract_text_from_bytes
from app.services.vector_store import VectorStoreService


class IngestionService:
    def __init__(
        self,
        vector_store: VectorStoreService,
        document_repo: DocumentRepository,
    ) -> None:
        self.vector_store = vector_store
        self.document_repo = document_repo

    def ingest_file(
        self,
        filename: str,
        content: bytes,
        chunk_strategy: ChunkStrategy = "recursive",
    ) -> dict[str, Any]:
        # 1. Extract plain text from PDF or TXT bytes
        text, file_type = extract_text_from_bytes(filename, content)

        # 2. Split text into chunks using the chosen strategy
        chunks = chunk_text(text, strategy=chunk_strategy)
        if not chunks:
            raise ValueError(f"No readable text found in '{filename}'.")

        # 3. Store chunk embeddings + metadata in Qdrant
        document_id = str(uuid.uuid4())
        stored_count = self.vector_store.upsert_chunks(
            document_id=document_id,
            filename=filename,
            chunk_strategy=chunk_strategy,
            chunks=chunks,
        )

        # 4. Save document metadata in MongoDB
        record = self.document_repo.create_document(
            document_id=document_id,
            filename=filename,
            file_type=file_type,
            chunk_strategy=chunk_strategy,
            chunk_count=stored_count,
        )

        return {
            "document_id": document_id,
            "filename": filename,
            "file_type": file_type,
            "chunk_strategy": chunk_strategy,
            "chunk_count": stored_count,
            "created_at": record.get("created_at"),
        }