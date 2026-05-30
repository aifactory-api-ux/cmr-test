"""Tests for opportunities endpoints."""

import pytest
from datetime import datetime, timezone, timedelta
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.models import Base, User, Opportunity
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
        yield mock_config


@pytest.fixture
def client(seeded_db, mock_settings):
    from fastapi import FastAPI
    from backend.routers.opportunities import router as opportunities_router

    app = FastAPI()

    app.include_router(opportunities_router)

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def auth_headers(seeded_db, mock_settings):
    user = seeded_db.query(User).first()
    token = create_access_token(data={"sub": user.id, "email": user.email})
    return {"Authorization": f"Bearer {token}"}


class TestListOpportunities:
    def test_list_opportunities_returns_paginated_results(self, client, auth_headers):
        response = client.get("/api/opportunities", headers=auth_headers)
        assert response.status_code == 200

        data = response.json()
        assert "total" in data
        assert "page" in data
        assert "page_size" in data
        assert "opportunities" in data
        assert data["total"] == 5
        assert data["page"] == 1
        assert data["page_size"] == 10
        assert len(data["opportunities"]) == 5

    def test_list_opportunities_with_pagination(self, client, auth_headers):
        response = client.get("/api/opportunities?page=1&page_size=2", headers=auth_headers)
        assert response.status_code == 200

        data = response.json()
        assert data["total"] == 5
        assert data["page"] == 1
        assert data["page_size"] == 2
        assert len(data["opportunities"]) == 2

    def test_list_opportunities_filter_by_status(self, client, auth_headers):
        response = client.get("/api/opportunities?status=nuevo", headers=auth_headers)
        assert response.status_code == 200

        data = response.json()
        assert data["total"] == 1
        assert all(opp["status"] == "nuevo" for opp in data["opportunities"])

    def test_list_opportunities_filter_by_priority(self, client, auth_headers):
        response = client.get("/api/opportunities?priority=alta", headers=auth_headers)
        assert response.status_code == 200

        data = response.json()
        assert data["total"] == 3
        assert all(opp["priority"] == "alta" for opp in data["opportunities"])

    def test_list_opportunities_filter_by_search(self, client, auth_headers):
        response = client.get("/api/opportunities?search=chatbot", headers=auth_headers)
        assert response.status_code == 200

        data = response.json()
        assert data["total"] == 2
        assert all("chatbot" in opp["title"].lower() for opp in data["opportunities"])

    def test_list_opportunities_requires_auth(self, client):
        response = client.get("/api/opportunities")
        assert response.status_code == 401


class TestCreateOpportunity:
    def test_create_opportunity_success(self, client, auth_headers, seeded_db):
        user = seeded_db.query(User).first()
        new_opportunity = {
            "title": "Nuevo Proyecto de IA",
            "description": "Descripción del nuevo proyecto",
            "status": "nuevo",
            "priority": "alta",
            "estimated_value": 10000000,
            "currency": "CLP",
            "responsible_id": user.id,
        }

        response = client.post("/api/opportunities", json=new_opportunity, headers=auth_headers)
        assert response.status_code == 201

        data = response.json()
        assert data["title"] == "Nuevo Proyecto de IA"
        assert data["status"] == "nuevo"
        assert data["priority"] == "alta"
        assert data["active"] is True

    def test_create_opportunity_with_invalid_responsible_fails(self, client, auth_headers):
        new_opportunity = {
            "title": "Nuevo Proyecto",
            "description": "Descripción",
            "status": "nuevo",
            "priority": "alta",
            "estimated_value": 10000000,
            "currency": "CLP",
            "responsible_id": "non-existent-id",
        }

        response = client.post("/api/opportunities", json=new_opportunity, headers=auth_headers)
        assert response.status_code == 400

    def test_create_opportunity_requires_auth(self, client, seeded_db):
        user = seeded_db.query(User).first()
        new_opportunity = {
            "title": "Nuevo Proyecto",
            "responsible_id": user.id,
        }

        response = client.post("/api/opportunities", json=new_opportunity)
        assert response.status_code == 401


class TestGetOpportunityDetail:
    def test_get_opportunity_detail_success(self, client, auth_headers, seeded_db):
        opportunity = seeded_db.query(Opportunity).first()

        response = client.get(f"/api/opportunities/{opportunity.id}", headers=auth_headers)
        assert response.status_code == 200

        data = response.json()
        assert data["id"] == opportunity.id
        assert data["title"] == opportunity.title

    def test_get_opportunity_not_found(self, client, auth_headers):
        response = client.get(f"/api/opportunities/{generate_uuid()}", headers=auth_headers)
        assert response.status_code == 404


class TestUpdateOpportunity:
    def test_update_opportunity_success(self, client, auth_headers, seeded_db):
        opportunity = seeded_db.query(Opportunity).first()

        update_data = {
            "title": "Título Actualizado",
            "status": "en_proceso",
        }

        response = client.put(
            f"/api/opportunities/{opportunity.id}",
            json=update_data,
            headers=auth_headers
        )
        assert response.status_code == 200

        data = response.json()
        assert data["title"] == "Título Actualizado"
        assert data["status"] == "en_proceso"

    def test_update_opportunity_not_found(self, client, auth_headers):
        update_data = {"title": "Título Actualizado"}

        response = client.put(
            f"/api/opportunities/{generate_uuid()}",
            json=update_data,
            headers=auth_headers
        )
        assert response.status_code == 404


class TestDeleteOpportunity:
    def test_logical_delete_sets_active_false(self, client, auth_headers, seeded_db):
        opportunity = seeded_db.query(Opportunity).first()

        response = client.delete(
            f"/api/opportunities/{opportunity.id}?logical=true",
            headers=auth_headers
        )
        assert response.status_code == 204

        seeded_db.refresh(opportunity)
        assert opportunity.active is False

    def test_delete_opportunity_not_found(self, client, auth_headers):
        response = client.delete(
            f"/api/opportunities/{generate_uuid()}",
            headers=auth_headers
        )
        assert response.status_code == 404


class TestOpportunityFiltering:
    def test_filter_by_multiple_criteria(self, client, auth_headers):
        response = client.get(
            "/api/opportunities?status=en_proceso&priority=media",
            headers=auth_headers
        )
        assert response.status_code == 200

        data = response.json()
        assert all(
            opp["status"] == "en_proceso" and opp["priority"] == "media"
            for opp in data["opportunities"]
        )

    def test_filter_by_responsible(self, client, auth_headers, seeded_db):
        user = seeded_db.query(User).first()

        response = client.get(
            f"/api/opportunities?responsible_id={user.id}",
            headers=auth_headers
        )
        assert response.status_code == 200

        data = response.json()
        assert all(opp["responsible_id"] == user.id for opp in data["opportunities"])

    def test_search_filters_by_description(self, client, auth_headers):
        response = client.get(
            "/api/opportunities?search=ML",
            headers=auth_headers
        )
        assert response.status_code == 200

        data = response.json()
        assert data["total"] == 1
        assert "ML" in data["opportunities"][0]["description"]
