"""Health check router."""

from datetime import datetime

from fastapi import APIRouter

from backend.schemas import HealthCheckResponse
from backend.shared.utils import now_utc

router = APIRouter(prefix="", tags=["health"])


@router.get("/api/health", response_model=HealthCheckResponse)
async def health_check():
    """Health check endpoint returning status and timestamp."""
    return HealthCheckResponse(
        status="ok",
        timestamp=now_utc(),
        service="cmr-test-api",
        version="1.0.0",
    )