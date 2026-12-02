
import json
from groq import Groq
from app.core.config import get_settings
from app.repositories.booking_repository import BookingRepository
from app.services.memory import get_chat_history, save_chat_turn
from app.services.vector_store import VectorStoreService


settings = get_settings()
client = Groq(api_key=settings.GROQ_API_KEY)

def run_chat(
    session_id: str,
    user_message: str,
    vector_store: VectorStoreService,
    booking_repo: BookingRepository
):

    results = vector_store.search(user_message, top_k=4)

    context = ""

    for result in results:
        context += f"{result['filename']}: {result['text']}\n"

    if not context:
        context = "No relevant documents found."

    history = get_chat_history(session_id)

    prompt = f"""
    You are a helpful assistant.

    Answer questions using the provided document content.
    If the answer is not available, say you don't know.

    If the user wants to book an interview, collect:
    - Name
    - Email
    - Date
    - Time

    If any detail is missing, ask the user for it.
    Only confirm booking when all four details are available.

    Return only valid JSON in this format:

    {{
        "reply": "Your response",
        "book_interview": false,
        "booking": {{
            "name": "",
            "email": "",
            "date": "",
            "time": ""
        }}
    }}

    Document content:
    {context}
    """

    messages = [{"role": "system", "content": prompt}]

    messages.extend(history)

    messages.append({
        "role": "user",
        "content": user_message
    })

    response = client.chat.completions.create(
        model=settings.GROQ_MODEL,
        messages=messages,
        temperature=0.2,
        response_format={"type": "json_object"}
    )

    answer = response.choices[0].message.content or "{}"
    data = json.loads(answer)

    reply = data.get("reply", "Sorry, something went wrong.")

    booking = None

    if data.get("book_interview") is True:

        details = data.get("booking", {})

        name = details.get("name", "").strip()
        email = details.get("email", "").strip()
        date = details.get("date", "").strip()
        time = details.get("time", "").strip()

        if name and email and date and time:
            booking = booking_repo.create_booking(
                name=name,
                email=email,
                date=date,
                time=time,
                session_id=session_id
            )

    save_chat_turn(session_id, user_message, reply)

    sources = []

    for result in results:
        sources.append({
            "filename": result["filename"],
            "score": round(result["score"], 4)
        })

    return {
        "session_id": session_id,
        "reply": reply,
        "sources": sources,
        "booking_confirmed": booking is not None,
        "booking": booking
    }
