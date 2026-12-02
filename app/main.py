from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.api.routes.chat import router as chat_router
from app.api.routes.ingest import router as ingest_router
from app.core.config import get_settings
from app.services.vector_store import VectorStoreService


async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    app.state.vector_store = VectorStoreService()
    yield


settings = get_settings()
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    lifespan=lifespan,
)
app.include_router(ingest_router)
app.include_router(chat_router)