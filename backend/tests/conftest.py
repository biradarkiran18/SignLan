import pytest
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from app.core.database import Base
from app.models.base import User, Lesson, Gesture
import uuid
from datetime import datetime, timezone

# Test database URL
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

@pytest.fixture
async def test_db():
    """Create in-memory test database"""
    engine = create_async_engine(TEST_DATABASE_URL, echo=False)
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    async_session_maker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session_maker() as session:
        yield session
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

@pytest.fixture
async def sample_user(test_db):
    """Create a sample user for testing"""
    from app.core.security import hash_password
    
    user = User(
        id=uuid.uuid4(),
        email="test@example.com",
        username="testuser",
        hashed_password=hash_password("password123"),
        created_at=datetime.now(timezone.utc),
    )
    test_db.add(user)
    await test_db.commit()
    await test_db.refresh(user)
    return user

@pytest.fixture
async def sample_lesson(test_db):
    """Create a sample lesson for testing"""
    lesson = Lesson(
        id=uuid.uuid4(),
        title="ISL Alphabet - A",
        description="Learn the sign for letter A",
        track="alphabet",
        level=1,
        xp_reward=10,
        order_idx=0,
    )
    test_db.add(lesson)
    await test_db.commit()
    await test_db.refresh(lesson)
    return lesson

@pytest.fixture
async def sample_gesture(test_db):
    """Create a sample gesture for testing"""
    gesture = Gesture(
        id=uuid.uuid4(),
        label="Hello",
        category="greeting",
        description="Waving hand gesture",
        class_idx=0,
    )
    test_db.add(gesture)
    await test_db.commit()
    await test_db.refresh(gesture)
    return gesture
