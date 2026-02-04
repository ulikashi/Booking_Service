import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_session
from app.models.room import Room
from app.models.user import User
from app.schemas.room import RoomCreate, RoomOut

router = APIRouter()


@router.post("", response_model=RoomOut, status_code=status.HTTP_201_CREATED)
async def create_room(
    payload: RoomCreate,
    session: AsyncSession = Depends(get_session),
    _: User = Depends(get_current_user),
) -> RoomOut:
    room = Room(name=payload.name, capacity=payload.capacity)
    session.add(room)
    await session.commit()
    await session.refresh(room)
    return room


@router.get("", response_model=list[RoomOut])
async def list_rooms(session: AsyncSession = Depends(get_session), _: User = Depends(get_current_user)) -> list[RoomOut]:
    result = await session.execute(select(Room).order_by(Room.created_at.desc()))
    return list(result.scalars().all())


@router.get("/{room_id}", response_model=RoomOut)
async def get_room(
    room_id: uuid.UUID,
    session: AsyncSession = Depends(get_session),
    _: User = Depends(get_current_user),
) -> RoomOut:
    result = await session.execute(select(Room).where(Room.id == room_id))
    room = result.scalar_one_or_none()
    if room is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Room not found")
    return room
