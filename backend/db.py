"""Database connection, session management, initialization, and seeding."""

import os
from typing import Generator
from contextlib import contextmanager

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

from backend.models import Base
from backend.shared.utils import generate_uuid, hash_password, now_utc

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./cmr_test.db")

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {},
    echo=os.getenv("SQLALCHEMY_ECHO", "false").lower() == "true",
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Generator[Session, None, None]:
    """Dependency to get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@contextmanager
def get_db_context() -> Generator[Session, None, None]:
    """Context manager for database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Initialize database tables."""
    Base.metadata.create_all(bind=engine)


def seed_db() -> None:
    """Seed database with initial data if empty."""
    from backend.models import User, Opportunity

    with get_db_context() as db:
        user_count = db.query(User).count()
        if user_count > 0:
            return

        password_hash, salt = hash_password("password123", "seed_salt_12345")
        now = now_utc()

        users = [
            User(
                id=generate_uuid(),
                name="Juan Pérez",
                email="juan.perez@apiux.cl",
                password_hash=password_hash,
                created_at=now,
            ),
            User(
                id=generate_uuid(),
                name="María González",
                email="maria.gonzalez@apiux.cl",
                password_hash=password_hash,
                created_at=now,
            ),
            User(
                id=generate_uuid(),
                name="Carlos Rodríguez",
                email="carlos.rodriguez@apiux.cl",
                password_hash=password_hash,
                created_at=now,
            ),
        ]
        db.add_all(users)
        db.commit()

        opportunities_data = [
            {
                "title": "Implementación de Chatbot IA para Banco Central",
                "description": "Proyecto de implementación de chatbot con IA generativa para atención al cliente",
                "status": "nuevo",
                "priority": "alta",
                "estimated_value": 50000000,
                "currency": "CLP",
            },
            {
                "title": "Sistema de Análisis de Sentimiento para Retail",
                "description": "Plataforma de ML para análisis de sentimiento en redes sociales",
                "status": "en_proceso",
                "priority": "alta",
                "estimated_value": 35000000,
                "currency": "CLP",
            },
            {
                "title": "Dashboard Predictivo para Empresa de Seguros",
                "description": "Dashboard con modelos predictivos para gestión de carteras",
                "status": "negociacion",
                "priority": "media",
                "estimated_value": 28000000,
                "currency": "CLP",
            },
            {
                "title": "Chatbot Multilingual para Empresa de Turismo",
                "description": "Asistente virtual con soporte para 5 idiomas",
                "status": "ganado",
                "priority": "alta",
                "estimated_value": 45000000,
                "currency": "USD",
            },
            {
                "title": "Automatización de Resumen de Documentos con LLM",
                "description": "Sistema de resumen automático de contratos legales",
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
                responsible_id=users[i % len(users)].id,
                next_followup=None,
                observations=f"Seguimiento inicial registrado el {now.date()}",
                created_at=now,
                updated_at=now,
                active=True,
            )
            db.add(opportunity)

        db.commit()


if __name__ == "__main__":
    print("Initializing database...")
    init_db()
    print("Seeding database...")
    seed_db()
    print("Database ready!")