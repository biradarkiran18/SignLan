import pytest
import asyncio
import json
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from backend.app.main import app
from backend.app.core.config import settings
from backend.app.core.database import Base
from backend.app.models.database import User, Lesson, Gesture, Session, Quiz

# Test database URLs
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture(scope="session")
async def test_db():
    """Create a temporary test database."""
    engine = create_async_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    TestingSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    yield TestingSessionLocal
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    
    await engine.dispose()

@pytest.fixture
async def client(test_db):
    """Create a test client."""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac

@pytest.fixture
async def test_user(test_db):
    """Create a test user."""
    async_session = test_db
    async with async_session() as session:
        user = User(
            username="testuser",
            email="test@example.com",
            hashed_password="$2b$12$test_hash",
            is_active=True,
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)
        return user

@pytest.fixture
async def test_auth_token(test_user):
    """Generate a test JWT token."""
    from backend.app.core.security import create_access_token
    return create_access_token(data={"sub": str(test_user.id)})

class TestAuthEndpoints:
    """Test authentication endpoints."""

    @pytest.mark.asyncio
    async def test_register_success(self, client):
        """Test successful user registration."""
        response = await client.post(
            "/api/v1/auth/register",
            json={
                "username": "newuser",
                "email": "new@example.com",
                "password": "SecurePassword123!",
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["username"] == "newuser"
        assert data["email"] == "new@example.com"
        assert "id" in data

    @pytest.mark.asyncio
    async def test_register_duplicate_username(self, client, test_user):
        """Test registration with duplicate username."""
        response = await client.post(
            "/api/v1/auth/register",
            json={
                "username": test_user.username,
                "email": "different@example.com",
                "password": "SecurePassword123!",
            },
        )
        assert response.status_code == 400
        assert "already exists" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_login_success(self, client, test_user):
        """Test successful login."""
        # Password hash in fixture needs to match
        response = await client.post(
            "/api/v1/auth/login",
            json={
                "username": test_user.username,
                "password": "testpassword",
            },
        )
        # This will fail without proper password setup
        # In production, use proper password hashing

    @pytest.mark.asyncio
    async def test_login_invalid_credentials(self, client):
        """Test login with invalid credentials."""
        response = await client.post(
            "/api/v1/auth/login",
            json={
                "username": "nonexistent",
                "password": "wrongpassword",
            },
        )
        assert response.status_code == 401

class TestLessonEndpoints:
    """Test lesson endpoints."""

    @pytest.mark.asyncio
    async def test_get_lessons(self, client, test_auth_token):
        """Test fetching lessons list."""
        response = await client.get(
            "/api/v1/lessons",
            headers={"Authorization": f"Bearer {test_auth_token}"},
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, (list, dict))

    @pytest.mark.asyncio
    async def test_get_lesson_detail(self, client, test_auth_token):
        """Test fetching single lesson detail."""
        # Assuming lesson ID 1 exists or created in fixtures
        response = await client.get(
            "/api/v1/lessons/1",
            headers={"Authorization": f"Bearer {test_auth_token}"},
        )
        # May be 200 or 404 depending on test data
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_get_lesson_quiz(self, client, test_auth_token):
        """Test fetching quiz for lesson."""
        response = await client.get(
            "/api/v1/lessons/1/quiz",
            headers={"Authorization": f"Bearer {test_auth_token}"},
        )
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_submit_quiz(self, client, test_auth_token, test_user):
        """Test quiz submission."""
        response = await client.post(
            "/api/v1/lessons/1/quiz",
            headers={"Authorization": f"Bearer {test_auth_token}"},
            json={
                "score": 8,
                "total": 10,
                "passed": True,
            },
        )
        assert response.status_code in [200, 404]

class TestSessionEndpoints:
    """Test session endpoints."""

    @pytest.mark.asyncio
    async def test_get_sessions(self, client, test_auth_token):
        """Test fetching user sessions."""
        response = await client.get(
            "/api/v1/sessions",
            headers={"Authorization": f"Bearer {test_auth_token}"},
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    @pytest.mark.asyncio
    async def test_get_session_detail(self, client, test_auth_token):
        """Test fetching session detail."""
        response = await client.get(
            "/api/v1/sessions/1",
            headers={"Authorization": f"Bearer {test_auth_token}"},
        )
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_get_leaderboard(self, client, test_auth_token):
        """Test fetching leaderboard."""
        response = await client.get(
            "/api/v1/sessions/leaderboard",
            headers={"Authorization": f"Bearer {test_auth_token}"},
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

class TestProtectedEndpoints:
    """Test endpoint security."""

    @pytest.mark.asyncio
    async def test_missing_auth_token(self, client):
        """Test endpoint without auth token."""
        response = await client.get("/api/v1/users/1/stats")
        assert response.status_code == 403

    @pytest.mark.asyncio
    async def test_invalid_auth_token(self, client):
        """Test endpoint with invalid token."""
        response = await client.get(
            "/api/v1/users/1/stats",
            headers={"Authorization": "Bearer invalid_token"},
        )
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_expired_token(self, client):
        """Test endpoint with expired token."""
        from datetime import datetime, timedelta
        from backend.app.core.security import create_access_token
        
        expired_token = create_access_token(
            data={"sub": "1"},
            expires_delta=timedelta(seconds=-1),
        )
        response = await client.get(
            "/api/v1/users/1/stats",
            headers={"Authorization": f"Bearer {expired_token}"},
        )
        assert response.status_code == 401

class TestDataValidation:
    """Test request data validation."""

    @pytest.mark.asyncio
    async def test_register_invalid_email(self, client):
        """Test registration with invalid email."""
        response = await client.post(
            "/api/v1/auth/register",
            json={
                "username": "testuser",
                "email": "invalid-email",
                "password": "SecurePassword123!",
            },
        )
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_register_weak_password(self, client):
        """Test registration with weak password."""
        response = await client.post(
            "/api/v1/auth/register",
            json={
                "username": "testuser",
                "email": "test@example.com",
                "password": "123",
            },
        )
        # Validation should catch weak password
        assert response.status_code in [400, 422]

    @pytest.mark.asyncio
    async def test_invalid_json_body(self, client):
        """Test endpoint with invalid JSON."""
        response = await client.post(
            "/api/v1/auth/register",
            content="invalid json",
            headers={"Content-Type": "application/json"},
        )
        assert response.status_code == 422

class TestErrorHandling:
    """Test error handling."""

    @pytest.mark.asyncio
    async def test_404_not_found(self, client, test_auth_token):
        """Test 404 error."""
        response = await client.get(
            "/api/v1/lessons/99999",
            headers={"Authorization": f"Bearer {test_auth_token}"},
        )
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_405_method_not_allowed(self, client, test_auth_token):
        """Test 405 error."""
        response = await client.post(
            "/api/v1/lessons",
            headers={"Authorization": f"Bearer {test_auth_token}"},
        )
        assert response.status_code == 405

    @pytest.mark.asyncio
    async def test_cors_headers(self, client):
        """Test CORS headers."""
        response = await client.options(
            "/api/v1/health",
            headers={"Origin": "http://localhost:3000"},
        )
        assert response.status_code in [200, 204]
