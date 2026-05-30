"""Shared Pydantic models and enums for CMR test."""

from datetime import datetime
from typing import Optional, List, Literal
from pydantic import BaseModel, Field
from enum import Enum


class StatusEnum(str, Enum):
    NUEVO = "nuevo"
    EN_PROCESO = "en_proceso"
    NEGOCIACION = "negociacion"
    GANADO = "ganado"
    PERDIDO = "perdido"
    DESACTIVADO = "desactivado"


class PriorityEnum(str, Enum):
    ALTA = "alta"
    MEDIA = "media"
    BAJA = "baja"


class CurrencyEnum(str, Enum):
    CLP = "CLP"
    USD = "USD"
    EUR = "EUR"
    MXN = "MXN"


class UserBase(BaseModel):
    id: str
    name: str
    email: str
    created_at: datetime


class UserCreate(BaseModel):
    name: str
    email: str
    password: str


class User(UserBase):
    password_hash: str


class OpportunityBase(BaseModel):
    id: str
    title: str
    description: Optional[str] = None
    status: Literal['nuevo', 'en_proceso', 'negociacion', 'ganado', 'perdido', 'desactivado']
    priority: Literal['alta', 'media', 'baja']
    estimated_value: float
    currency: Literal['CLP', 'USD', 'EUR', 'MXN']
    responsible_id: str
    next_followup: Optional[datetime] = None
    observations: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    active: bool = True


class OpportunityCreate(BaseModel):
    title: str
    description: Optional[str] = None
    status: Literal['nuevo', 'en_proceso', 'negociacion', 'ganado', 'perdido']
    priority: Literal['alta', 'media', 'baja']
    estimated_value: float
    currency: Literal['CLP', 'USD', 'EUR', 'MXN']
    responsible_id: str
    next_followup: Optional[datetime] = None
    observations: Optional[str] = None


class OpportunityUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[Literal['nuevo', 'en_proceso', 'negociacion', 'ganado', 'perdido']] = None
    priority: Optional[Literal['alta', 'media', 'baja']] = None
    estimated_value: Optional[float] = None
    currency: Optional[Literal['CLP', 'USD', 'EUR', 'MXN']] = None
    responsible_id: Optional[str] = None
    next_followup: Optional[datetime] = None
    observations: Optional[str] = None
    active: Optional[bool] = None


class OpportunityFilter(BaseModel):
    status: Optional[Literal['nuevo', 'en_proceso', 'negociacion', 'ganado', 'perdido', 'desactivado']] = None
    responsible_id: Optional[str] = None
    priority: Optional[Literal['alta', 'media', 'baja']] = None
    search: Optional[str] = None
    page: int = 1
    page_size: int = 10


class OpportunityListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    opportunities: List[OpportunityBase]


class AISummaryBase(BaseModel):
    id: str
    opportunity_id: str
    summary: str
    priority_recommendation: str
    created_at: datetime


class AISummaryCreate(BaseModel):
    opportunity_id: str
    summary: str
    priority_recommendation: str


class AISummary(AISummaryBase):
    pass


class AIQueryRequest(BaseModel):
    question: str
    filters: Optional[OpportunityFilter] = None


class AIQueryResponse(BaseModel):
    answer: str
    opportunities: Optional[List[OpportunityBase]] = None
    trace_id: Optional[str] = None


class AuthRequest(BaseModel):
    email: str
    password: str


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserBase


class HealthCheckResponse(BaseModel):
    status: Literal['ok']
    timestamp: datetime
    service: str = "cmr-test-api"
    version: str = "1.0.0"