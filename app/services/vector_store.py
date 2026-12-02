
import uuid
from typing import Any

from fastembed import TextEmbedding
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams

from app.core.config import get_settings


class VectorStoreService:

    def __init__(self, collection_name: str = "documents"):

        settings = get_settings()
        self.collection_name = collection_name
        self.embedder = TextEmbedding(
            model_name=settings.EMBEDDING_MODEL
        )

        if settings.QDRANT_URL:
            self.client = QdrantClient(
                url=settings.QDRANT_URL,
                api_key=settings.QDRANT_API_KEY or None
            )
        else:
            self.client = QdrantClient(path="./qdrant_data")

        if not self.client.collection_exists(collection_name):
            self.client.create_collection(
                collection_name=collection_name,
                vectors_config=VectorParams(
                    size=settings.EMBEDDING_DIMENSION,
                    distance=Distance.COSINE
                )
            )

    def upsert_chunks(
        self,
        document_id: str,
        filename: str,
        chunk_strategy: str,
        chunks: list[str]
    ) -> int:

        points = []
        embeddings = self.embedder.embed(chunks)

        for index, embedding in enumerate(embeddings):

            points.append(
                PointStruct(
                    id=str(uuid.uuid4()),
                    vector=embedding.tolist(),
                    payload={
                        "document_id": document_id,
                        "filename": filename,
                        "chunk_strategy": chunk_strategy,
                        "chunk_index": index,
                        "text": chunks[index]
                    }
                )
            )

        self.client.upsert(
            collection_name=self.collection_name,
            points=points
        )

        return len(points)

    def search(
        self,
        query: str,
        top_k: int = 4
    ) -> list[dict[str, Any]]:

        query_embedding = list(
            self.embedder.embed([query])
        )[0].tolist()

        results = self.client.query_points(
            collection_name=self.collection_name,
            query=query_embedding,
            limit=top_k
        )

        matches = []

        for point in results.points:

            payload = point.payload or {}

            matches.append({
                "text": payload.get("text", ""),
                "filename": payload.get("filename", "unknown"),
                "document_id": payload.get("document_id", ""),
                "score": float(point.score or 0.0)
            })

        return matches
