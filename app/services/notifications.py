import json
from typing import Any, Dict

from redis.asyncio import Redis

CHANNEL_NAME = "bookings"


def booking_event(event_type: str, payload: Dict[str, Any]) -> str:
    return json.dumps({"type": event_type, **payload}, default=str)


async def publish_booking_event(redis: Redis, event_type: str, payload: Dict[str, Any]) -> None:
    message = booking_event(event_type, payload)
    await redis.publish(CHANNEL_NAME, message)
