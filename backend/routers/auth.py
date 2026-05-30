"""Authentication router with login endpoint."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.db import get_db
from backend.auth import login
from backend.schemas import AuthRequest, AuthResponse


router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
async def auth_login(
    auth_request: AuthRequest,
    db: Session = Depends(get_db),
):
    """Authenticate user and return JWT token.

    This endpoint:
    1. Validates the user's credentials (email and password)
    2. Returns a JWT access token on success
    3. Returns 401 Unauthorized on invalid credentials

    The response includes:
    - access_token: JWT token for API authentication
    - token_type: Always "bearer"
    - user: Basic user information
    """
    auth_response = login(db, auth_request)

    if not auth_response:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return auth_response