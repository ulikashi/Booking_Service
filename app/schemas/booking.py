import uuid
from datetime import datetime, timezone

from pydantic import BaseModel, ConfigDict, field_validator

from app.utils.constants import BOOKING_STATUSES


class BookingCreate(BaseModel):
    room_id: uuid.UUID
    start_time: datetime
    end_time: datetime

    @field_validator("start_time", "end_time")
    @classmethod
    def _ensure_tz_and_utc(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            raise ValueError("datetime must include timezone")
        return value.astimezone(timezone.utc)

    @field_validator("end_time")
    @classmethod
    def _validate_interval(cls, value: datetime, info):
        start_time = info.data.get("start_time")
        if start_time and value <= start_time:
            raise ValueError("end_time must be greater than start_time")
        return value


class BookingStatusUpdate(BaseModel):
    status: str

    @field_validator("status")
    @classmethod
    def _validate_status(cls, value: str) -> str:
        if value not in BOOKING_STATUSES:
            raise ValueError("invalid status")
        return value


class BookingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    room_id: uuid.UUID
    user_id: uuid.UUID
    start_time: datetime
    end_time: datetime
    status: str
    created_at: datetime
