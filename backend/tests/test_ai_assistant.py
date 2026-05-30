"""Tests for AI Assistant endpoints."""

import pytest
from datetime import datetime, timezone, timedelta
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.models import Base, User, Opportunity, AISummary
from backend.db import get_db
from backend.auth import create_access_token
from backend.shared.utils import generate_uuid, hash_password, now_utc


SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(scope="function")
def db_session():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    yield db
    db.close()
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def seeded_db(db_session):
    password_hash, salt = hash_password("password123", "seed_salt_12345")
    now = now_utc()

    user1 = User(
        id=generate_uuid(),
        name="Juan Pérez",
        email="juan.perez@apiux.cl",
        password_hash=password_hash,
        created_at=now,
    )
    user2 = User(
        id=generate_uuid(),
        name="María González",
        email="maria.gonzalez@apiux.cl",
        password_hash=password_hash,
        created_at=now,
    )

    db_session.add_all([user1, user2])
    db_session.commit()

    opportunities_data = [
        {
            "title": "Implementación de Chatbot IA para Banco Central",
            "description": "Proyecto de chatbot con IA",
            "status": "nuevo",
            "priority": "alta",
            "estimated_value": 50000000,
            "currency": "CLP",
        },
        {
            "title": "Sistema de Análisis de Sentimiento para Retail",
            "description": "Plataforma de ML",
            "status": "en_proceso",
            "priority": "alta",
            "estimated_value": 35000000,
            "currency": "CLP",
        },
        {
            "title": "Dashboard Predictivo para Seguros",
            "description": "Dashboard predictivo",
            "status": "negociacion",
            "priority": "media",
            "estimated_value": 28000000,
            "currency": "CLP",
        },
        {
            "title": "Chatbot Multilingual para Turismo",
            "description": "Asistente virtual multilingue",
            "status": "ganado",
            "priority": "alta",
            "estimated_value": 45000000,
            "currency": "USD",
        },
        {
            "title": "Automatización de Resumen de Documentos",
            "description": "Sistema de resumen con LLM",
            "status": "en_proceso",
            "priority": "media",
            "estimated_value": 22000000,
            "currency": "CLP",
        },
    ]

    for i, opp_data in enumerate(opportunities_data):
        opportunity = Opportunity(
            id=generate_uuid(),
            title=opp_data["title"],
            description=opp_data["description"],
            status=opp_data["status"],
            priority=opp_data["priority"],
            estimated_value=opp_data["estimated_value"],
            currency=opp_data["currency"],
            responsible_id=user1.id if i % 2 == 0 else user2.id,
            next_followup=None,
            observations=f"Seguimiento inicial",
            created_at=now,
            updated_at=now,
            active=True,
        )
        db_session.add(opportunity)

    db_session.commit()
    return db_session


@pytest.fixture
def mock_settings():
    with patch("backend.auth.get_config") as mock_config:
        mock_config.return_value.SECRET_KEY = "test_secret_key_12345"
        mock_config.return_value.ALGORITHM = "HS256"
        mock_config.return_value.ACCESS_TOKEN_EXPIRE_MINUTES = 30
        mock_config.return_value.AI_API_URL = "https://api.openai.com/v1/chat/completions"
        mock_config.return_value.AI_API_KEY = "test-api-key"
        mock_config.return_value.AI_MODEL = "gpt-4o-mini"
        mock_config.return_value.AI_TIMEOUT = 30
        yield mock_config


@pytest.fixture
def mock_ai_settings():
    with patch("backend.ai_service.get_config") as mock_config:
        mock_config.return_value.AI_API_URL = "https://api.openai.com/v1/chat/completions"
        mock_config.return_value.AI_API_KEY = "test-api-key"
        mock_config.return_value.AI_MODEL = "gpt-4o-mini"
        mock_config.return_value.AI_TIMEOUT = 30
        yield mock_config


@pytest.fixture
def client(seeded_db, mock_settings, mock_ai_settings):
    from fastapi import FastAPI
    from backend.routers.ai_assistant import router as ai_router
    from backend.routers.opportunities import router as opportunities_router

    app = FastAPI()

    app.include_router(ai_router)
    app.include_router(opportunities_router)

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def auth_headers(seeded_db, mock_settings):
    user = seeded_db.query(User).first()
    token = create_access_token(data={"sub": user.id, "email": user.email})
    return {"Authorization": f"Bearer {token}"}


class TestAIQuery:
    def test_query_requires_auth(self, client):
        response = client.post(
            "/api/ai/query",
            json={"question": "¿Cuáles son las oportunidades de alta prioridad?"}
        )
        assert response.status_code == 401

    @patch("backend.ai_service.call_ai_api")
    def test_query_opportunities_success(self, mock_call_ai, client, auth_headers, seeded_db):
        mock_call_ai.return_value = '{"summary": "Hay 3 oportunidades de alta prioridad.", "priority_recommendation": "alta"}'

        response = client.post(
            "/api/ai/query",
            json={"question": "¿Cuáles son las oportunidades de alta prioridad?"},
            headers=auth_headers,
        )
        assert response.status_code == 200

        data = response.json()
        assert "answer" in data
        assert "trace_id" in data
        assert data["answer"] == '{"summary": "Hay 3 oportunidades de alta prioridad.", "priority_recommendation": "alta"}'

    @patch("backend.ai_service.call_ai_api")
    def test_query_with_filters(self, mock_call_ai, client, auth_headers, seeded_db):
        mock_call_ai.return_value = "Hay 2 oportunidades en proceso."

        response = client.post(
            "/api/ai/query",
            json={
                "question": "¿Cuántas oportunidades hay?",
                "filters": {"status": "en_proceso", "page": 1, "page_size": 10}
            },
            headers=auth_headers,
        )
        assert response.status_code == 200

        data = response.json()
        assert "answer" in data
        assert data["trace_id"] is not None

    def test_query_validation_error(self, client, auth_headers):
        response = client.post(
            "/api/ai/query",
            json={},
            headers=auth_headers,
        )
        assert response.status_code == 422


class TestAISummaryEndpoints:
    def test_get_summaries_requires_auth(self, client, seeded_db):
        opportunity = seeded_db.query(Opportunity).first()
        response = client.get(f"/api/ai/opportunities/{opportunity.id}/ai-summary")
        assert response.status_code == 401

    def test_get_summaries_opportunity_not_found(self, client, auth_headers):
        response = client.get(
            f"/api/ai/opportunities/{generate_uuid()}/ai-summary",
            headers=auth_headers,
        )
        assert response.status_code == 404

    def test_get_summaries_empty(self, client, auth_headers, seeded_db):
        opportunity = seeded_db.query(Opportunity).first()

        response = client.get(
            f"/api/ai/opportunities/{opportunity.id}/ai-summary",
            headers=auth_headers,
        )
        assert response.status_code == 200
        assert response.json() == []

    def test_create_summary_opportunity_not_found(self, client, auth_headers):
        response = client.post(
            f"/api/ai/opportunities/{generate_uuid()}/ai-summary",
            headers=auth_headers,
        )
        assert response.status_code == 404

    @patch("backend.ai_service.call_ai_api")
    def test_create_summary_success(self, mock_call_ai, client, auth_headers, seeded_db):
        mock_call_ai.return_value = '{"summary": "Oportunidad de alto valor para Banco Central.", "priority_recommendation": "alta"}'

        opportunity = seeded_db.query(Opportunity).first()

        response = client.post(
            f"/api/ai/opportunities/{opportunity.id}/ai-summary",
            headers=auth_headers,
        )
        assert response.status_code == 201

        data = response.json()
        assert "id" in data
        assert data["opportunity_id"] == opportunity.id
        assert data["summary"] == "Oportunidad de alto valor para Banco Central."
        assert data["priority_recommendation"] == "alta"
        assert "created_at" in data

    @patch("backend.ai_service.call_ai_api")
    def test_get_summaries_after_create(self, mock_call_ai, client, auth_headers, seeded_db):
        mock_call_ai.return_value = '{"summary": "Test summary.", "priority_recommendation": "media"}'

        opportunity = seeded_db.query(Opportunity).first()

        client.post(
            f"/api/ai/opportunities/{opportunity.id}/ai-summary",
            headers=auth_headers,
        )

        response = client.get(
            f"/api/ai/opportunities/{opportunity.id}/ai-summary",
            headers=auth_headers,
        )
        assert response.status_code == 200

        data = response.json()
        assert len(data) == 1
        assert data[0]["summary"] == "Test summary."

    @patch("backend.ai_service.call_ai_api")
    def test_create_summary_fallback_on_ai_error(self, mock_call_ai, client, auth_headers, seeded_db):
        from backend.ai_service import AIServiceError

        mock_call_ai.side_effect = AIServiceError("AI API Error")

        opportunity = seeded_db.query(Opportunity).first()

        response = client.post(
            f"/api/ai/opportunities/{opportunity.id}/ai-summary",
            headers=auth_headers,
        )
        assert response.status_code == 201

        data = response.json()
        assert data["summary"] is not None
        assert data["priority_recommendation"] == opportunity.priority


class TestAIServiceHelpers:
    def test_build_opportunities_context(self, seeded_db):
        from backend.ai_service import build_opportunities_context

        opportunities = seeded_db.query(Opportunity).limit(2).all()
        context = build_opportunities_context(opportunities)

        assert len(opportunities) == 2
        assert "Chatbot IA para Banco Central" in context
        assert "Sistema de Análisis de Sentimiento" in context
        assert "nuevo" in context
        assert "en_proceso" in context

    def test_build_opportunities_context_empty(self):
        from backend.ai_service import build_opportunities_context

        context = build_opportunities_context([])
        assert "No opportunities found" in context
