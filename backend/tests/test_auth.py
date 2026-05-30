"""Tests for authentication module."""

import pytest
from datetime import datetime, timezone
from unittest.mock import MagicMock, patch

from backend.auth import (
    verify_password_bcrypt,
    hash_password_bcrypt,
    create_access_token,
    decode_access_token,
    authenticate_user,
    login,
    get_current_user
)
from backend.schemas import AuthRequest


class TestPasswordHashing:
    """Test password hashing functions."""
    
    def test_hash_password_bcrypt_returns_hash(self):
        """Test that hash_password_bcrypt returns a bcrypt hash."""
        password = "test_password_123"
        hashed = hash_password_bcrypt(password)
        
        assert hashed is not None
        assert hashed != password
        assert hashed.startswith("$2")
    
    def test_verify_password_bcrypt_correct(self):
        """Test verifying correct password."""
        password = "test_password_123"
        hashed = hash_password_bcrypt(password)
        
        result = verify_password_bcrypt(password, hashed)
        assert result is True
    
    def test_verify_password_bcrypt_incorrect(self):
        """Test verifying incorrect password."""
        password = "test_password_123"
        hashed = hash_password_bcrypt(password)
        
        result = verify_password_bcrypt("wrong_password", hashed)
        assert result is False


class TestJWTTokens:
    """Test JWT token functions."""
    
    @patch('backend.auth.get_config')
    def test_create_access_token_returns_token(self, mock_get_config):
        """Test that create_access_token returns a JWT string."""
        mock_config = MagicMock()
        mock_config.SECRET_KEY = "test_secret_key_12345678901234567890"
        mock_config.ALGORITHM = "HS256"
        mock_config.ACCESS_TOKEN_EXPIRE_MINUTES = 30
        mock_get_config.return_value = mock_config
        
        data = {"sub": "user_id_123", "email": "test@example.com"}
        token = create_access_token(data)
        
        assert token is not None
        assert isinstance(token, str)
        assert len(token) > 20
    
    @patch('backend.auth.get_config')
    def test_decode_access_token_valid(self, mock_get_config):
        """Test decoding a valid token."""
        mock_config = MagicMock()
        mock_config.SECRET_KEY = "test_secret_key_12345678901234567890"
        mock_config.ALGORITHM = "HS256"
        mock_config.ACCESS_TOKEN_EXPIRE_MINUTES = 30
        mock_get_config.return_value = mock_config
        
        data = {"sub": "user_id_123", "email": "test@example.com"}
        token = create_access_token(data)
        
        payload = decode_access_token(token)
        
        assert payload is not None
        assert payload["sub"] == "user_id_123"
        assert payload["email"] == "test@example.com"
    
    @patch('backend.auth.get_config')
    def test_decode_access_token_invalid(self, mock_get_config):
        """Test decoding an invalid token."""
        mock_config = MagicMock()
        mock_config.SECRET_KEY = "test_secret_key_12345678901234567890"
        mock_config.ALGORITHM = "HS256"
        mock_get_config.return_value = mock_config
        
        payload = decode_access_token("invalid.token.here")
        
        assert payload is None
    
    @patch('backend.auth.get_config')
    def test_decode_access_token_wrong_secret(self, mock_get_config):
        """Test decoding with wrong secret."""
        mock_config = MagicMock()
        mock_config.SECRET_KEY = "test_secret_key_12345678901234567890"
        mock_config.ALGORITHM = "HS256"
        mock_config.ACCESS_TOKEN_EXPIRE_MINUTES = 30
        mock_get_config.return_value = mock_config
        
        data = {"sub": "user_id_123", "email": "test@example.com"}
        token = create_access_token(data)
        
        mock_config.SECRET_KEY = "different_secret_key_123456789012345"
        payload = decode_access_token(token)
        
        assert payload is None


class TestAuthenticateUser:
    """Test user authentication."""
    
    def test_authenticate_user_success(self):
        """Test successful user authentication."""
        mock_db = MagicMock()
        mock_user = MagicMock()
        mock_user.email = "test@example.com"
        mock_user.password_hash = hash_password_bcrypt("password123")
        
        mock_db.query.return_value.filter.return_value.first.return_value = mock_user
        
        result = authenticate_user(mock_db, "test@example.com", "password123")
        
        assert result == mock_user
    
    def test_authenticate_user_wrong_email(self):
        """Test authentication with wrong email."""
        mock_db = MagicMock()
        mock_db.query.return_value.filter.return_value.first.return_value = None
        
        result = authenticate_user(mock_db, "wrong@example.com", "password123")
        
        assert result is None
    
    def test_authenticate_user_wrong_password(self):
        """Test authentication with wrong password."""
        mock_db = MagicMock()
        mock_user = MagicMock()
        mock_user.email = "test@example.com"
        mock_user.password_hash = hash_password_bcrypt("password123")
        
        mock_db.query.return_value.filter.return_value.first.return_value = mock_user
        
        result = authenticate_user(mock_db, "test@example.com", "wrongpassword")
        
        assert result is None


class TestLogin:
    """Test login function."""
    
    @patch('backend.auth.get_config')
    def test_login_success(self, mock_get_config):
        """Test successful login."""
        mock_config = MagicMock()
        mock_config.SECRET_KEY = "test_secret_key_12345678901234567890"
        mock_config.ALGORITHM = "HS256"
        mock_config.ACCESS_TOKEN_EXPIRE_MINUTES = 30
        mock_get_config.return_value = mock_config
        
        mock_db = MagicMock()
        mock_user = MagicMock()
        mock_user.id = "user_id_123"
        mock_user.name = "Test User"
        mock_user.email = "test@example.com"
        mock_user.created_at = datetime.now(timezone.utc)
        mock_user.password_hash = hash_password_bcrypt("password123")
        
        mock_db.query.return_value.filter.return_value.first.return_value = mock_user
        
        auth_request = AuthRequest(email="test@example.com", password="password123")
        result = login(mock_db, auth_request)
        
        assert result is not None
        assert result.access_token is not None
        assert result.token_type == "bearer"
        assert result.user.email == "test@example.com"
    
    @patch('backend.auth.get_config')
    def test_login_failure(self, mock_get_config):
        """Test failed login."""
        mock_db = MagicMock()
        mock_db.query.return_value.filter.return_value.first.return_value = None
        
        auth_request = AuthRequest(email="wrong@example.com", password="wrong")
        result = login(mock_db, auth_request)
        
        assert result is None


class TestGetCurrentUser:
    """Test get_current_user function."""
    
    @patch('backend.auth.get_config')
    def test_get_current_user_success(self, mock_get_config):
        """Test getting current user with valid token."""
        mock_config = MagicMock()
        mock_config.SECRET_KEY = "test_secret_key_12345678901234567890"
        mock_config.ALGORITHM = "HS256"
        mock_config.ACCESS_TOKEN_EXPIRE_MINUTES = 30
        mock_get_config.return_value = mock_config
        
        data = {"sub": "user_id_123", "email": "test@example.com"}
        token = create_access_token(data)
        
        mock_db = MagicMock()
        mock_user = MagicMock()
        mock_user.id = "user_id_123"
        mock_db.query.return_value.filter.return_value.first.return_value = mock_user
        
        result = get_current_user(token, mock_db)
        
        assert result == mock_user
    
    @patch('backend.auth.get_config')
    def test_get_current_user_invalid_token(self, mock_get_config):
        """Test getting current user with invalid token."""
        mock_get_config.return_value = MagicMock()
        
        mock_db = MagicMock()
        result = get_current_user("invalid.token", mock_db)
        
        assert result is None
    
    @patch('backend.auth.get_config')
    def test_get_current_user_user_not_found(self, mock_get_config):
        """Test getting current user when user doesn't exist."""
        mock_config = MagicMock()
        mock_config.SECRET_KEY = "test_secret_key_12345678901234567890"
        mock_config.ALGORITHM = "HS256"
        mock_config.ACCESS_TOKEN_EXPIRE_MINUTES = 30
        mock_get_config.return_value = mock_config
        
        data = {"sub": "nonexistent_user_id", "email": "test@example.com"}
        token = create_access_token(data)
        
        mock_db = MagicMock()
        mock_db.query.return_value.filter.return_value.first.return_value = None
        
        result = get_current_user(token, mock_db)
        
        assert result is None