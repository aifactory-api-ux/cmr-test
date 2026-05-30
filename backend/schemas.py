"""Pydantic schemas for API endpoints."""

from datetime import datetime
from typing import Optional, List, Literal

from backend.shared.models import (
    UserBase,
    UserCreate,
    User,
    OpportunityBase,
    OpportunityCreate,
    OpportunityUpdate,
    OpportunityFilter,
    OpportunityListResponse,
    AISummaryBase,
    AISummaryCreate,
    AISummary,
    AIQueryRequest,
    AIQueryResponse,
    AuthRequest,
    AuthResponse,
    HealthCheckResponse,
    StatusEnum,
    PriorityEnum,
    CurrencyEnum,
)

__all__ = [
    "UserBase",
    "UserCreate",
    "User",
    "OpportunityBase",
    "OpportunityCreate",
    "OpportunityUpdate",
    "OpportunityFilter",
    "OpportunityListResponse",
    "AISummaryBase",
    "AISummaryCreate",
    "AISummary",
    "AIQueryRequest",
    "AIQueryResponse",
    "AuthRequest",
    "AuthResponse",
    "HealthCheckResponse",
    "StatusEnum",
    "PriorityEnum",
    "CurrencyEnum",
]