import os
import uuid
from datetime import datetime, timezone, timedelta

import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.models.base import Base
from app.models.room import Room
from app.models.user import User

TEST_DB_URL = "sqlite+aiosqlite:////tmp/booking_test.db"


@pytest_asyncio.fixture(scope="session", autouse=True)
async def setup_db():
    if os.path.exists("/tmp/booking_test.db"):
        os.remove("/tmp/booking_test.db")
    engine = create_async_engine(TEST_DB_URL, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()


@pytest_asyncio.fixture()
async def session() -> AsyncSession:
    engine = create_async_engine(TEST_DB_URL, echo=False)
    Session = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    async with Session() as session:
        yield session
    await engine.dispose()


@pytest_asyncio.fixture()
async def sample_data(session: AsyncSession):
    user = User(id=uuid.uuid4(), email="user@example.com", password_hash="x")
    room = Room(id=uuid.uuid4(), name="Room A", capacity=4)
    session.add_all([user, room])
    await session.commit()
    return user, room
