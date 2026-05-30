"""SQLAlchemy ORM models for CMR test."""

from datetime import datetime
from typing import Optional, List
from sqlalchemy import String, Float, Boolean, DateTime, ForeignKey, Index, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy.sql import func


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False, default="visor")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), nullable=False)

    opportunities: Mapped[List["Opportunity"]] = relationship("Opportunity", back_populates="responsible", cascade="all, delete-orphan")


from backend.schemas import OpportunityBase

class Opportunity(Base):
    __tablename__ = "opportunities"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(50), nullable=False, default="nuevo", index=True)
    priority: Mapped[str] = mapped_column(String(20), nullable=False, default="media", index=True)
    estimated_value: Mapped[float] = mapped_column(Float, nullable=False)
    currency: Mapped[str] = mapped_column(String(10), nullable=False, default="CLP")
    responsible_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    next_followup: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    observations: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), onupdate=func.now(), nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False, index=True)

    responsible: Mapped["User"] = relationship("User", back_populates="opportunities")
    ai_summaries: Mapped[List["AISummary"]] = relationship("AISummary", back_populates="opportunity", cascade="all, delete-orphan")

    __table_args__ = (
        Index("idx_opportunities_status_priority", "status", "priority"),
        Index("idx_opportunities_responsible_active", "responsible_id", "active"),
    )

    def to_base(self) -> OpportunityBase:
        """Convert model to OpportunityBase schema."""
        return OpportunityBase(
            id=self.id,
            title=self.title,
            description=self.description,
            status=self.status,
            priority=self.priority,
            estimated_value=self.estimated_value,
            currency=self.currency,
            responsible_id=self.responsible_id,
            next_followup=self.next_followup,
            observations=self.observations,
            created_at=self.created_at,
            updated_at=self.updated_at,
            active=self.active,
        )


class AISummary(Base):
    __tablename__ = "ai_summaries"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    opportunity_id: Mapped[str] = mapped_column(String(36), ForeignKey("opportunities.id"), nullable=False, index=True)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    priority_recommendation: Mapped[str] = mapped_column(String(500), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), nullable=False)

    opportunity: Mapped["Opportunity"] = relationship("Opportunity", back_populates="ai_summaries")