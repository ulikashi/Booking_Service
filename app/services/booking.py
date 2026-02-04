from datetime import datetime
from typing import Iterable

from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.booking import Booking
from app.utils.constants import BOOKING_STATUS_CANCELED, BOOKING_STATUS_PENDING, BOOKING_STATUSES


async def has_overlap(
    session: AsyncSession,
    room_id,
    start_time: datetime,
    end_time: datetime,
) -> bool:
    stmt = select(Booking.id).where(
        and_(
            Booking.room_id == room_id,
            Booking.status != BOOKING_STATUS_CANCELED,
            Booking.start_time < end_time,
            Booking.end_time > start_time,
        )
    )
    result = await session.execute(stmt)
    return result.first() is not None


def default_status() -> str:
    return BOOKING_STATUS_PENDING


def validate_status(value: str) -> str:
    if value not in BOOKING_STATUSES:
        raise ValueError("invalid status")
    return value
