from fastapi import APIRouter, Request
from pydantic import BaseModel

from app.db.mongodb import get_database
from app.repositories.booking_repository import BookingRepository
from app.services.rag_service import run_chat

router = APIRouter(prefix="/api/v1", tags=["chat"])


class ChatRequest(BaseModel):
    session_id: str = "default"
    message: str


@router.post("/chat")
def chat_endpoint(payload: ChatRequest, request: Request) -> dict:
    db = get_database()
    booking_repo = BookingRepository(db)

    return run_chat(
        session_id=payload.session_id,
        user_message=payload.message,
        vector_store=request.app.state.vector_store,
        booking_repo=booking_repo,
    )