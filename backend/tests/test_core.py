import pytest
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent))

def test_imports():
    """Test that all core modules can be imported"""
    from app.core.config import settings
    from app.core.database import engine, Base
    assert settings.APP_NAME == "Vaani-Verse"

def test_models_defined():
    """Test that models are properly defined"""
    from app.models.base import User, Lesson, Gesture
    assert hasattr(User, '__tablename__')
    assert hasattr(Lesson, '__tablename__')
    assert hasattr(Gesture, '__tablename__')

def test_security_functions():
    """Test security/crypto functions"""
    from app.core.security import (
        hash_password, verify_password, create_access_token, decode_token
    )
    
    # Test password hashing
    password = "test_password123"
    hashed = hash_password(password)
    assert hashed != password
    assert verify_password(password, hashed)
    assert not verify_password("wrong_password", hashed)
    
    # Test JWT token creation and decoding
    token_data = {"sub": "test-user-id"}
    token = create_access_token(token_data)
    assert token is not None
    
    payload = decode_token(token)
    assert payload is not None
    assert payload["sub"] == "test-user-id"

def test_invalid_token_decode():
    """Test that invalid tokens return None"""
    from app.core.security import decode_token
    
    assert decode_token("invalid.token.here") is None
    assert decode_token("") is None

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
