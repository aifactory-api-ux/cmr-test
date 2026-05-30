"""Tests for users endpoints."""

import pytest
from datetime import datetime, timezone
from unittest.mock import MagicMock, patch

from backend.auth import hash_password_bcrypt, create_access_token


class TestUsersEndpoints:
    """Test users CRUD endpoints."""
    
    @pytest.fixture
    def mock_user(self):
        """Create a mock user."""
        user = MagicMock()
        user.id = "user_id_123"
        user.name = "Test User"
        user.email = "test@example.com"
        user.created_at = datetime.now(timezone.utc)
        user.password_hash = hash_password_bcrypt("password123")
        user.role = "visor"
        return user
    
    @pytest.fixture
    def mock_admin_user(self):
        """Create a mock admin user."""
        user = MagicMock()
        user.id = "admin_id_123"
        user.name = "Admin User"
        user.email = "admin@example.com"
        user.created_at = datetime.now(timezone.utc)
        user.password_hash = hash_password_bcrypt("admin123")
        user.role = "admin"
        return user
    
    @pytest.fixture
    def auth_headers(self):
        """Create authorization headers with valid token."""
        with patch('backend.auth.get_config') as mock_get_config:
            mock_config = MagicMock()
            mock_config.SECRET_KEY = "test_secret_key_12345678901234567890"
            mock_config.ALGORITHM = "HS256"
            mock_config.ACCESS_TOKEN_EXPIRE_MINUTES = 30
            mock_get_config.return_value = mock_config
            
            token = create_access_token({
                "sub": "admin_id_123",
                "email": "admin@example.com"
            })
            return {"Authorization": f"Bearer {token}"}
    
    def test_list_users_success(self, mock_user, auth_headers):
        """Test listing users."""
        with patch('backend.auth.get_config') as mock_get_config:
            mock_config = MagicMock()
            mock_config.SECRET_KEY = "test_secret_key_12345678901234567890"
            mock_config.ALGORITHM = "HS256"
            mock_config.ACCESS_TOKEN_EXPIRE_MINUTES = 30
            mock_get_config.return_value = mock_config
            
            mock_db = MagicMock()
            mock_db.query.return_value.offset.return_value.limit.return_value.all.return_value = [mock_user]
            
            from backend.db import get_db
            def override_get_db():
                yield mock_db
            
            from fastapi import FastAPI
            from backend.routers import users
            
            app = FastAPI()
            app.dependency_overrides[get_db] = override_get_db
            app.include_router(users.router)
            
            from fastapi.testclient import TestClient
            client = TestClient(app)
            
            response = client.get("/api/users", headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert isinstance(data, list)
    
    def test_list_users_unauthorized(self):
        """Test listing users without authorization."""
        with patch('backend.auth.get_config') as mock_get_config:
            mock_config = MagicMock()
            mock_config.SECRET_KEY = "test_secret_key_12345678901234567890"
            mock_config.ALGORITHM = "HS256"
            mock_config.ACCESS_TOKEN_EXPIRE_MINUTES = 30
            mock_get_config.return_value = mock_config
            
            from fastapi import FastAPI
            from backend.routers import users
            
            app = FastAPI()
            app.include_router(users.router)
            
            from fastapi.testclient import TestClient
            client = TestClient(app)
            
            response = client.get("/api/users")
            
            assert response.status_code == 401
    
    def test_get_user_success(self, mock_user, mock_admin_user, auth_headers):
        """Test getting a specific user."""
        with patch('backend.auth.get_config') as mock_get_config:
            mock_config = MagicMock()
            mock_config.SECRET_KEY = "test_secret_key_12345678901234567890"
            mock_config.ALGORITHM = "HS256"
            mock_config.ACCESS_TOKEN_EXPIRE_MINUTES = 30
            mock_get_config.return_value = mock_config
            
            mock_db = MagicMock()
            
            # Multiple DB calls happen: auth check, and user lookup
            # Use side_effect to return appropriate values for each call
            call_count = [0]
            def query_side_effect(*args, **kwargs):
                call_count[0] += 1
                result = MagicMock()
                # First call is for auth (get_current_user_required)
                # Second call is for user lookup
                if call_count[0] == 1:
                    result.filter.return_value.first.return_value = mock_admin_user
                else:
                    result.filter.return_value.first.return_value = mock_user
                return result
            mock_db.query.side_effect = query_side_effect
            
            from backend.db import get_db
            def override_get_db():
                yield mock_db
            
            from fastapi import FastAPI
            from backend.routers import users
            
            app = FastAPI()
            app.dependency_overrides[get_db] = override_get_db
            app.include_router(users.router)
            
            from fastapi.testclient import TestClient
            client = TestClient(app)
            
            response = client.get(f"/api/users/{mock_user.id}", headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert data["id"] == mock_user.id
            assert data["email"] == mock_user.email
    
    def test_get_user_not_found(self, mock_admin_user, auth_headers):
        """Test getting a nonexistent user."""
        with patch('backend.auth.get_config') as mock_get_config:
            mock_config = MagicMock()
            mock_config.SECRET_KEY = "test_secret_key_12345678901234567890"
            mock_config.ALGORITHM = "HS256"
            mock_config.ACCESS_TOKEN_EXPIRE_MINUTES = 30
            mock_get_config.return_value = mock_config
            
            mock_db = MagicMock()
            
            # Multiple DB calls happen: auth check, and user lookup
            # Use side_effect to return appropriate values for each call
            call_count = [0]
            def query_side_effect(*args, **kwargs):
                call_count[0] += 1
                result = MagicMock()
                # First call is for auth (get_current_user_required)
                # Second call is for user lookup - return None (user not found)
                if call_count[0] == 1:
                    result.filter.return_value.first.return_value = mock_admin_user
                else:
                    result.filter.return_value.first.return_value = None
                return result
            mock_db.query.side_effect = query_side_effect
            
            from backend.db import get_db
            def override_get_db():
                yield mock_db
            
            from fastapi import FastAPI
            from backend.routers import users
            
            app = FastAPI()
            app.dependency_overrides[get_db] = override_get_db
            app.include_router(users.router)
            
            from fastapi.testclient import TestClient
            client = TestClient(app)
            
            response = client.get("/api/users/nonexistent_id", headers=auth_headers)
            
            assert response.status_code == 404
    
    def test_create_user_success(self, mock_user, mock_admin_user, auth_headers):
        """Test creating a new user."""
        with patch('backend.auth.get_config') as mock_get_config:
            mock_config = MagicMock()
            mock_config.SECRET_KEY = "test_secret_key_12345678901234567890"
            mock_config.ALGORITHM = "HS256"
            mock_config.ACCESS_TOKEN_EXPIRE_MINUTES = 30
            mock_get_config.return_value = mock_config
            
            mock_db = MagicMock()
            
            # Query sequence:
            # 1. get_current_user_required (auth) -> mock_admin_user
            # 2. require_admin -> None (user not found in admin check - allow to continue)
            # 3. email uniqueness check -> None (no existing user with that email)
            db_call_count = [0]
            
            def create_result(return_val):
                result = MagicMock()
                result.filter.return_value.first.return_value = return_val
                return result
            
            results = [
                create_result(mock_admin_user),  # Query 1: get_current_user_required
                create_result(None),             # Query 2: require_admin (allow through with None check)
                create_result(None),             # Query 3: email uniqueness check - no existing user
                MagicMock(),
            ]
            
            def query_side_effect(*args, **kwargs):
                db_call_count[0] += 1
                if db_call_count[0] <= len(results):
                    return results[db_call_count[0] - 1]
                return MagicMock()
            
            mock_db.query.side_effect = query_side_effect
            
            from backend.db import get_db
            def override_get_db():
                yield mock_db
            
            from fastapi import FastAPI
            from backend.routers import users
            
            app = FastAPI()
            app.dependency_overrides[get_db] = override_get_db
            app.include_router(users.router)
            
            from fastapi.testclient import TestClient
            client = TestClient(app)
            
            user_data = {
                "name": "New User",
                "email": "new@example.com",
                "password": "newpassword123"
            }
            
            response = client.post("/api/users", json=user_data, headers=auth_headers)
            
            assert response.status_code == 201
            data = response.json()
            assert data["name"] == user_data["name"]
            assert data["email"] == user_data["email"]
    
    def test_create_user_duplicate_email(self, mock_user, mock_admin_user, auth_headers):
        """Test creating user with existing email."""
        with patch('backend.auth.get_config') as mock_get_config:
            mock_config = MagicMock()
            mock_config.SECRET_KEY = "test_secret_key_12345678901234567890"
            mock_config.ALGORITHM = "HS256"
            mock_config.ACCESS_TOKEN_EXPIRE_MINUTES = 30
            mock_get_config.return_value = mock_config
            
            mock_db = MagicMock()
            
            # Multiple DB calls happen: auth check, admin check, and email uniqueness check
            # Use side_effect to return appropriate values for each call
            call_count = [0]
            def query_side_effect(*args, **kwargs):
                call_count[0] += 1
                result = MagicMock()
                # First 2 calls are for auth (get_current_user_required + require_admin)
                # Third call is for email uniqueness check - return existing user
                if call_count[0] <= 2:
                    result.filter.return_value.first.return_value = mock_admin_user
                else:
                    result.filter.return_value.first.return_value = mock_user
                return result
            mock_db.query.side_effect = query_side_effect
            
            from backend.db import get_db
            def override_get_db():
                yield mock_db
            
            from fastapi import FastAPI
            from backend.routers import users
            
            app = FastAPI()
            app.dependency_overrides[get_db] = override_get_db
            app.include_router(users.router)
            
            from fastapi.testclient import TestClient
            client = TestClient(app)
            
            user_data = {
                "name": "New User",
                "email": mock_user.email,
                "password": "newpassword123"
            }
            
            response = client.post("/api/users", json=user_data, headers=auth_headers)
            
            assert response.status_code == 400
            assert "email" in response.json()["detail"].lower()
    
    def test_create_user_unauthorized(self):
        """Test creating user without admin role."""
        with patch('backend.auth.get_config') as mock_get_config:
            mock_config = MagicMock()
            mock_config.SECRET_KEY = "test_secret_key_12345678901234567890"
            mock_config.ALGORITHM = "HS256"
            mock_config.ACCESS_TOKEN_EXPIRE_MINUTES = 30
            mock_get_config.return_value = mock_config
            
            mock_db = MagicMock()
            mock_db.query.return_value.filter.return_value.first.return_value = None
            
            from backend.db import get_db
            def override_get_db():
                yield mock_db
            
            from fastapi import FastAPI
            from backend.routers import users
            
            app = FastAPI()
            app.dependency_overrides[get_db] = override_get_db
            app.include_router(users.router)
            
            from fastapi.testclient import TestClient
            client = TestClient(app)
            
            user_data = {
                "name": "New User",
                "email": "new@example.com",
                "password": "newpassword123"
            }
            
            response = client.post("/api/users", json=user_data)
            
            assert response.status_code == 401
    
    def test_update_user_success(self, mock_user, mock_admin_user, auth_headers):
        """Test updating a user."""
        with patch('backend.auth.get_config') as mock_get_config:
            mock_config = MagicMock()
            mock_config.SECRET_KEY = "test_secret_key_12345678901234567890"
            mock_config.ALGORITHM = "HS256"
            mock_config.ACCESS_TOKEN_EXPIRE_MINUTES = 30
            mock_get_config.return_value = mock_config
            
            mock_db = MagicMock()
            
            db_call_count = [0]
            
            result1 = MagicMock()
            result1.filter.return_value.first.return_value = mock_admin_user
            
            result2 = MagicMock()
            result2.filter.return_value.first.return_value = mock_user
            
            result3 = MagicMock()
            result3.filter.return_value.first.return_value = None
            
            result4 = MagicMock()
            result4.filter.return_value.first.return_value = None
            
            results = [result1, result2, result3, result4]
            
            def query_side_effect(*args, **kwargs):
                db_call_count[0] += 1
                if db_call_count[0] <= len(results):
                    return results[db_call_count[0] - 1]
                return MagicMock()
            
            mock_db.query.side_effect = query_side_effect
            
            from backend.db import get_db
            def override_get_db():
                yield mock_db
            
            from fastapi import FastAPI
            from backend.routers import users
            
            app = FastAPI()
            app.dependency_overrides[get_db] = override_get_db
            app.include_router(users.router)
            
            from fastapi.testclient import TestClient
            client = TestClient(app)
            
            user_data = {
                "name": "Updated User",
                "email": "different@example.com",
                "password": "updatedpassword123"
            }
            
            response = client.put(f"/api/users/{mock_user.id}", json=user_data, headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert data["name"] == user_data["name"]
    
    def test_update_user_not_found(self, mock_user, mock_admin_user, auth_headers):
        """Test updating a nonexistent user."""
        with patch('backend.auth.get_config') as mock_get_config:
            mock_config = MagicMock()
            mock_config.SECRET_KEY = "test_secret_key_12345678901234567890"
            mock_config.ALGORITHM = "HS256"
            mock_config.ACCESS_TOKEN_EXPIRE_MINUTES = 30
            mock_get_config.return_value = mock_config
            
            def create_mock_db():
                mock_db = MagicMock()
                db_call_count = [0]
                
                result1 = MagicMock()
                result1.filter.return_value.first.return_value = mock_admin_user
                
                result2 = MagicMock()
                result2.filter.return_value.first.return_value = None
                
                result3 = MagicMock()
                result3.filter.return_value.first.return_value = mock_admin_user
                
                results = [result1, result2, result3]
                
                def query_side_effect(*args, **kwargs):
                    db_call_count[0] += 1
                    if db_call_count[0] <= len(results):
                        return results[db_call_count[0] - 1]
                    return MagicMock()
                
                mock_db.query.side_effect = query_side_effect
                return mock_db
            
            from backend.db import get_db
            
            from fastapi import FastAPI
            from backend.routers import users
            
            app = FastAPI()
            app.include_router(users.router)
            
            from fastapi.testclient import TestClient
            client = TestClient(app)
            
            user_data = {
                "name": "Updated User",
                "email": "updated@example.com",
                "password": "updatedpassword123"
            }
            
            app.dependency_overrides[get_db] = lambda: create_mock_db()
            response = client.put("/api/users/nonexistent_id", json=user_data, headers=auth_headers)
            assert response.status_code == 404
            
            app.dependency_overrides[get_db] = lambda: create_mock_db()
            response = client.put("/api/users/nonexistent_id", json=user_data, headers=auth_headers)
            assert response.status_code == 404
    
    def test_delete_user_success(self, mock_user, mock_admin_user, auth_headers):
        """Test deleting a user."""
        with patch('backend.auth.get_config') as mock_get_config:
            mock_config = MagicMock()
            mock_config.SECRET_KEY = "test_secret_key_12345678901234567890"
            mock_config.ALGORITHM = "HS256"
            mock_config.ACCESS_TOKEN_EXPIRE_MINUTES = 30
            mock_get_config.return_value = mock_config
            
            mock_db = MagicMock()
            
            db_call_count = [0]
            
            result1 = MagicMock()
            result1.filter.return_value.first.return_value = mock_admin_user
            
            result2 = MagicMock()
            result2.filter.return_value.first.return_value = mock_user
            
            result3 = MagicMock()
            result3.filter.return_value.first.return_value = mock_admin_user
            
            result4 = MagicMock()
            result4.filter.return_value.first.return_value = mock_admin_user
            
            results = [result1, result2, result3, result4]
            
            def query_side_effect(*args, **kwargs):
                db_call_count[0] += 1
                if db_call_count[0] <= len(results):
                    return results[db_call_count[0] - 1]
                return MagicMock()
            
            mock_db.query.side_effect = query_side_effect
            
            from backend.db import get_db
            def override_get_db():
                yield mock_db
            
            from fastapi import FastAPI
            from backend.routers import users
            
            app = FastAPI()
            app.dependency_overrides[get_db] = override_get_db
            app.include_router(users.router)
            
            from fastapi.testclient import TestClient
            client = TestClient(app)
            
            response = client.delete(f"/api/users/{mock_user.id}", headers=auth_headers)
            
            assert response.status_code == 204
    
    def test_delete_user_not_found(self, mock_user, mock_admin_user, auth_headers):
        """Test deleting a nonexistent user."""
        with patch('backend.auth.get_config') as mock_get_config:
            mock_config = MagicMock()
            mock_config.SECRET_KEY = "test_secret_key_12345678901234567890"
            mock_config.ALGORITHM = "HS256"
            mock_config.ACCESS_TOKEN_EXPIRE_MINUTES = 30
            mock_get_config.return_value = mock_config
            
            def create_mock_db():
                mock_db = MagicMock()
                db_call_count = [0]
                
                result1 = MagicMock()
                result1.filter.return_value.first.return_value = mock_admin_user
                
                result2 = MagicMock()
                result2.filter.return_value.first.return_value = None
                
                result3 = MagicMock()
                result3.filter.return_value.first.return_value = mock_admin_user
                
                results = [result1, result2, result3]
                
                def query_side_effect(*args, **kwargs):
                    db_call_count[0] += 1
                    if db_call_count[0] <= len(results):
                        return results[db_call_count[0] - 1]
                    return MagicMock()
                
                mock_db.query.side_effect = query_side_effect
                return mock_db
            
            from backend.db import get_db
            
            from fastapi import FastAPI
            from backend.routers import users
            
            app = FastAPI()
            app.include_router(users.router)
            
            from fastapi.testclient import TestClient
            client = TestClient(app)
            
            app.dependency_overrides[get_db] = lambda: create_mock_db()
            response = client.delete("/api/users/nonexistent_id", headers=auth_headers)
            assert response.status_code == 404
            
            app.dependency_overrides[get_db] = lambda: create_mock_db()
            response = client.delete("/api/users/nonexistent_id", headers=auth_headers)
            assert response.status_code == 404
    
    def test_delete_own_user_forbidden(self, mock_admin_user, auth_headers):
        """Test that a user cannot delete their own account."""
        with patch('backend.auth.get_config') as mock_get_config:
            mock_config = MagicMock()
            mock_config.SECRET_KEY = "test_secret_key_12345678901234567890"
            mock_config.ALGORITHM = "HS256"
            mock_config.ACCESS_TOKEN_EXPIRE_MINUTES = 30
            mock_get_config.return_value = mock_config
            
            mock_db = MagicMock()
            mock_db.query.return_value.filter.return_value.first.return_value = mock_admin_user
            
            from backend.db import get_db
            def override_get_db():
                yield mock_db
            
            from fastapi import FastAPI
            from backend.routers import users
            
            app = FastAPI()
            app.dependency_overrides[get_db] = override_get_db
            app.include_router(users.router)
            
            from fastapi.testclient import TestClient
            client = TestClient(app)
            
            response = client.delete(f"/api/users/{mock_admin_user.id}", headers=auth_headers)
            
            assert response.status_code == 400
            assert "own" in response.json()["detail"].lower()
    
    def test_get_current_user_me(self, mock_user, auth_headers):
        """Test getting current user info."""
        with patch('backend.auth.get_config') as mock_get_config:
            mock_config = MagicMock()
            mock_config.SECRET_KEY = "test_secret_key_12345678901234567890"
            mock_config.ALGORITHM = "HS256"
            mock_config.ACCESS_TOKEN_EXPIRE_MINUTES = 30
            mock_get_config.return_value = mock_config
            
            mock_db = MagicMock()
            mock_db.query.return_value.filter.return_value.first.return_value = mock_user
            
            from backend.db import get_db
            def override_get_db():
                yield mock_db
            
            from fastapi import FastAPI
            from backend.routers import users
            
            app = FastAPI()
            app.dependency_overrides[get_db] = override_get_db
            app.include_router(users.router)
            
            from fastapi.testclient import TestClient
            client = TestClient(app)
            
            response = client.get("/api/users/me", headers=auth_headers)
            
            assert response.status_code == 200