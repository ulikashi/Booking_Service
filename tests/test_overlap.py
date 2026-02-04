from datetime import datetime, timezone, timedelta

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.booking import Booking
from app.services.booking import has_overlap
from app.utils.constants import BOOKING_STATUS_PENDING


@pytest.mark.asyncio
async def test_overlap_detection(session: AsyncSession, sample_data):
    user, room = sample_data
    start = datetime.now(timezone.utc)
    end = start + timedelta(hours=1)

    booking = Booking(
        room_id=room.id,
        user_id=user.id,
        start_time=start,
        end_time=end,
        status=BOOKING_STATUS_PENDING,
    )
    session.add(booking)
    await session.commit()

    assert await has_overlap(session, room.id, start + timedelta(minutes=10), end + timedelta(minutes=10))
    assert not await has_overlap(session, room.id, end + timedelta(minutes=1), end + timedelta(minutes=30))
