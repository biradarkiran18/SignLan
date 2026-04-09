import pytest
import sys
from pathlib import Path
from httpx import AsyncClient
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).parent.parent))

def test_register_user():
    """Test user registration"""
    from app.core.security import hash_password, verify_password
    
    password = "secure_password123"
    hashed = hash_password(password)
    
    # Verify password works
    assert verify_password(password, hashed)
    assert not verify_password("wrong_password", hashed)

def test_password_hashing():
    """Test password hashing is different each time"""
    from app.core.security import hash_password
    
    password = "test_password"
    hash1 = hash_password(password)
    hash2 = hash_password(password)
    
    # Different salts should produce different hashes
    assert hash1 != hash2

def test_token_creation_and_validation():
    """Test JWT token creation and validation"""
    from app.core.security import create_access_token, decode_token
    import time
    
    user_id = "550e8400-e29b-41d4-a716-446655440000"
    token = create_access_token({"sub": user_id})
    
    # Token should not be empty
    assert token is not None
    assert len(token) > 0
    
    # Decode should work
    payload = decode_token(token)
    assert payload is not None
    assert payload["sub"] == user_id
    assert "exp" in payload

def test_invalid_signatures():
    """Test that invalid tokens are rejected"""
    from app.core.security import decode_token
    
    # Tampered token should fail to decode
    assert decode_token("eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.invalid.signature") is None

def test_auth_schemas():
    """Test authentication Pydantic schemas"""
    from app.schemas import UserCreate, UserLogin, TokenResponse, UserResponse
    
    # Valid user creation
    user_create = UserCreate(
        email="test@example.com",
        username="testuser",
        password="password123"
    )
    assert user_create.email == "test@example.com"
    assert user_create.username == "testuser"
    
    # Invalid email should fail
    with pytest.raises(Exception):
        UserCreate(
            email="invalid-email",
            username="testuser",
            password="password123"
        )
    
    # Password too short should fail
    with pytest.raises(Exception):
        UserCreate(
            email="test@example.com",
            username="testuser",
            password="short"
        )
    
    # Username too short should fail
    with pytest.raises(Exception):
        UserCreate(
            email="test@example.com",
            username="ab",
            password="password123"
        )

def test_lesson_schemas():
    """Test lesson Pydantic schemas"""
    from app.schemas import LessonCreate, LessonResponse
    import uuid
    from datetime import datetime, timezone
    
    # Valid lesson
    lesson_data = {
        "title": "Learn A",
        "track": "alphabet",
        "level": 1,
        "order_idx": 0,
    }
    lesson = LessonCreate(**lesson_data)
    assert lesson.title == "Learn A"
    assert lesson.level == 1
    
    # Invalid level should fail
    with pytest.raises(Exception):
        LessonCreate(
            title="Learn A",
            track="alphabet",
            level=6,  # Max is 5
            order_idx=0,
        )

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
