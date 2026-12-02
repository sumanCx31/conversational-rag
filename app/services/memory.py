import json
import redis
from app.core.config import get_settings

settings = get_settings()
redis_client = redis.Redis.from_url(settings.REDIS_URL, decode_responses=True)

def get_chat_history(session_id: str, limit: int = 10):
    key = f"chat:{session_id}"
    messages = redis_client.lrange(key, -limit, -1)
    return [json.loads(msg) for msg in messages]


def save_chat_turn(session_id: str, user_msg: str, ai_msg: str):
    key = f"chat:{session_id}"
    redis_client.rpush(key, json.dumps({"role": "user", "content": user_msg}))
    redis_client.rpush(key, json.dumps({"role": "assistant", "content": ai_msg}))
    redis_client.ltrim(key, -10, -1)
    # Expire after 24 hours (86400 seconds)
    redis_client.expire(key, 86400)