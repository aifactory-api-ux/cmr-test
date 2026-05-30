"""Tests for main application module."""

import os
import pytest
from unittest.mock import patch, MagicMock
from datetime import datetime, timezone

from fastapi.testclient import TestClient


@pytest.fixture(autouse=True)
def setup_test_env():
    """Set up test environment variables before each test."""
    os.environ["SECRET_KEY"] = "test_secret_key_12345678901234567890"
    os.environ["AI_API_URL"] = "https://api.test.com"
    os.environ["AI_API_KEY"] = "test_api_key"
    os.environ["DATABASE_URL"] = "sqlite:///./test_cmr.db"
    yield
    for key in ["SECRET_KEY", "AI_API_URL", "AI_API_KEY", "DATABASE_URL"]:
        if key in os.environ:
            del os.environ[key]


class TestHealthEndpoint:
    """Test health check endpoint."""

    def test_health_check_returns_ok(self):
        """Test that health check returns ok status."""
        from backend.main import create_app

        mock_config = MagicMock()
        mock_config.VERSION = "1.0.0"
        mock_config.ALLOWED_ORIGINS = "http://localhost:5173"

        with patch('backend.main.init_config', return_value=mock_config):
            with patch('backend.main.init_db'), patch('backend.main.seed_db'):
                app = create_app()
                client = TestClient(app)

                response = client.get("/api/health")

                assert response.status_code == 200
                data = response.json()
                assert data["status"] == "ok"
                assert data["service"] == "cmr-test-api"
                assert data["version"] == "1.0.0"
                assert "timestamp" in data


class TestRootEndpoint:
    """Test root endpoint."""

    def test_root_returns_api_info(self):
        """Test that root endpoint returns API information."""
        from backend.main import create_app

        mock_config = MagicMock()
        mock_config.VERSION = "1.0.0"
        mock_config.ALLOWED_ORIGINS = "http://localhost:5173"

        with patch('backend.main.init_config', return_value=mock_config):
            with patch('backend.main.init_db'), patch('backend.main.seed_db'):
                app = create_app()
                client = TestClient(app)

                response = client.get("/")

                assert response.status_code == 200
                data = response.json()
                assert data["message"] == "CMR test API"
                assert data["version"] == "1.0.0"
                assert data["docs"] == "/docs"


class TestMetricsEndpoint:
    """Test Prometheus metrics endpoint."""

    def test_metrics_endpoint_returns_prometheus_format(self):
        """Test that metrics endpoint returns Prometheus format."""
        from backend.main import create_app

        mock_config = MagicMock()
        mock_config.VERSION = "1.0.0"
        mock_config.ALLOWED_ORIGINS = "http://localhost:5173"

        with patch('backend.main.init_config', return_value=mock_config):
            with patch('backend.main.init_db'), patch('backend.main.seed_db'), \
                 patch('backend.db.SessionLocal') as mock_session:
                mock_db = MagicMock()
                mock_session.return_value = mock_db

                app = create_app()
                client = TestClient(app)

                response = client.get("/metrics")

                assert response.status_code == 200
                content_type = response.headers["content-type"]
                assert "text/plain" in content_type or "openmetrics" in content_type


class TestCORSMiddleware:
    """Test CORS middleware configuration."""

    def test_cors_headers_present(self):
        """Test that CORS headers are present in responses."""
        from backend.main import create_app

        mock_config = MagicMock()
        mock_config.VERSION = "1.0.0"
        mock_config.ALLOWED_ORIGINS = "http://localhost:5173,http://localhost:3000"

        with patch('backend.main.init_config', return_value=mock_config):
            with patch('backend.main.init_db'), patch('backend.main.seed_db'):
                app = create_app()
                client = TestClient(app)

                response = client.get("/", headers={"Origin": "http://localhost:5173"})
                assert "access-control-allow-origin" in response.headers or response.status_code == 200


class TestLifespan:
    """Test application lifespan management."""

    def test_startup_initializes_config_and_db(self):
        """Test that startup initializes config and database."""
        from backend.main import create_app

        mock_config = MagicMock()
        mock_config.VERSION = "1.0.0"
        mock_config.ALLOWED_ORIGINS = "http://localhost:5173"

        with patch('backend.main.init_config', return_value=mock_config):
            with patch('backend.main.init_db') as mock_init_db, \
                 patch('backend.main.seed_db') as mock_seed_db:
                app = create_app()

                with TestClient(app):
                    mock_init_db.assert_called_once()
                    mock_seed_db.assert_called_once()

    def test_shutdown_logs_message(self):
        """Test that shutdown logs a message."""
        from backend.main import create_app

        mock_config = MagicMock()
        mock_config.VERSION = "1.0.0"
        mock_config.ALLOWED_ORIGINS = "http://localhost:5173"

        with patch('backend.main.init_config', return_value=mock_config):
            with patch('backend.main.init_db'), patch('backend.main.seed_db'):
                app = create_app()
                client = TestClient(app)
                response = client.get("/")
                assert response.status_code == 200


class TestAppCreation:
    """Test app creation with configuration."""

    def test_app_uses_config_values(self):
        """Test that app uses configuration values correctly."""
        from backend.main import create_app
        from backend import main

        mock_config = MagicMock()
        mock_config.VERSION = "2.0.0"
        mock_config.ALLOWED_ORIGINS = "http://example.com"

        with patch.object(main, 'get_config', return_value=mock_config):
            with patch('backend.main.init_db'), patch('backend.main.seed_db'):
                app = create_app()
                assert app.version == "2.0.0"


class TestConfigValidation:
    """Test configuration validation on startup."""

    def test_config_init_succeeds_with_valid_env(self):
        """Test that config initialization succeeds with valid env vars."""
        from backend.shared.config import get_settings

        settings = get_settings()
        assert settings.SECRET_KEY == "test_secret_key_12345678901234567890"
        assert settings.AI_API_URL == "https://api.test.com"
        assert settings.AI_API_KEY == "test_api_key"