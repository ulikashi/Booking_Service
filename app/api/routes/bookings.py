import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_session
from app.core.redis import get_redis
from app.models.booking import Booking
from app.models.room import Room
from app.models.user import User
from app.schemas.booking import BookingCreate, BookingOut, BookingStatusUpdate
from app.services.booking import default_status, has_overlap, validate_status
from app.services.notifications import publish_booking_event
from app.utils.constants import BOOKING_STATUS_APPROVED, BOOKING_STATUS_CANCELED

router = APIRouter()


def _normalize_dt(value: datetime | None) -> datetime | None:
    if value is None:
        return None
    if value.tzinfo is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="datetime must include timezone")
    return value.astimezone(timezone.utc)


@router.post("", response_model=BookingOut, status_code=status.HTTP_201_CREATED)
async def create_booking(
    payload: BookingCreate,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> BookingOut:
    result = await session.execute(select(Room).where(Room.id == payload.room_id))
    if result.scalar_one_or_none() is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Room not found")

    if await has_overlap(session, payload.room_id, payload.start_time, payload.end_time):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Booking overlaps with existing one")

    booking = Booking(
        room_id=payload.room_id,
        user_id=current_user.id,
        start_time=payload.start_time,
        end_time=payload.end_time,
        status=default_status(),
    )
    session.add(booking)
    await session.commit()
    await session.refresh(booking)

    redis = get_redis()
    await publish_booking_event(redis, "booking_created", BookingOut.model_validate(booking).model_dump())
    return booking


@router.get("", response_model=list[BookingOut])
async def list_bookings(
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
    room_id: uuid.UUID | None = Query(default=None),
    user_id: uuid.UUID | None = Query(default=None),
    status_value: str | None = Query(default=None, alias="status"),
    start_from: datetime | None = Query(default=None),
    end_to: datetime | None = Query(default=None),
) -> list[BookingOut]:
    if status_value is not None:
        validate_status(status_value)

    if user_id is not None and user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    start_from = _normalize_dt(start_from)
    end_to = _normalize_dt(end_to)

    conditions = []
    if room_id:
        conditions.append(Booking.room_id == room_id)
    conditions.append(Booking.user_id == (user_id or current_user.id))
    if status_value:
        conditions.append(Booking.status == status_value)
    if start_from:
        conditions.append(Booking.end_time >= start_from)
    if end_to:
        conditions.append(Booking.start_time <= end_to)

    stmt = select(Booking).where(and_(*conditions)).order_by(Booking.start_time.asc())
    result = await session.execute(stmt)
    return list(result.scalars().all())


@router.get("/{booking_id}", response_model=BookingOut)
async def get_booking(
    booking_id: uuid.UUID,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> BookingOut:
    result = await session.execute(select(Booking).where(Booking.id == booking_id))
    booking = result.scalar_one_or_none()
    if booking is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    if booking.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")
    return booking


@router.patch("/{booking_id}/status", response_model=BookingOut)
async def update_booking_status(
    booking_id: uuid.UUID,
    payload: BookingStatusUpdate,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> BookingOut:
    result = await session.execute(select(Booking).where(Booking.id == booking_id))
    booking = result.scalar_one_or_none()
    if booking is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    if booking.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    if payload.status not in {BOOKING_STATUS_APPROVED, BOOKING_STATUS_CANCELED}:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid status transition")

    booking.status = payload.status
    session.add(booking)
    await session.commit()
    await session.refresh(booking)

    redis = get_redis()
    await publish_booking_event(redis, "booking_status_changed", BookingOut.model_validate(booking).model_dump())
    return booking
