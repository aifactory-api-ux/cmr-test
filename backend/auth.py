"""Authentication module with JWT token handling."""

from datetime import datetime, timedelta, timezone
from typing import Optional

from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from backend.models import User
from backend.schemas import AuthRequest, AuthResponse, UserBase
from backend.shared.config import get_config
from backend.shared.utils import verify_password, now_utc


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password_bcrypt(password: str, hashed: str) -> bool:
    """Verify password using bcrypt."""
    return pwd_context.verify(password, hashed)


def hash_password_bcrypt(password: str) -> str:
    """Hash password using bcrypt."""
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create a JWT access token."""
    config = get_config()
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=config.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, config.SECRET_KEY, algorithm=config.ALGORITHM)
    return encoded_jwt


def decode_access_token(token: str) -> Optional[dict]:
    """Decode and validate a JWT access token."""
    config = get_config()
    try:
        payload = jwt.decode(token, config.SECRET_KEY, algorithms=[config.ALGORITHM])
        return payload
    except JWTError:
        return None


def authenticate_user(db: Session, email: str, password: str) -> Optional[User]:
    """Authenticate a user by email and password."""
    user = db.query(User).filter(User.email == email).first()
    if not user:
        return None
    
    if verify_password_bcrypt(password, user.password_hash):
        return user
    
    return None


def login(db: Session, auth_request: AuthRequest) -> Optional[AuthResponse]:
    """Authenticate user and return JWT token."""
    user = authenticate_user(db, auth_request.email, auth_request.password)
    if not user:
        return None
    
    config = get_config()
    access_token_expires = timedelta(minutes=config.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.id, "email": user.email},
        expires_delta=access_token_expires
    )
    
    user_base = UserBase(
        id=user.id,
        name=user.name,
        email=user.email,
        created_at=user.created_at
    )
    
    return AuthResponse(
        access_token=access_token,
        token_type="bearer",
        user=user_base
    )


def get_current_user(token: str, db: Session) -> Optional[User]:
    """Get current user from JWT token."""
    payload = decode_access_token(token)
    if not payload:
        return None
    
    user_id = payload.get("sub")
    if not user_id:
        return None
    
    user = db.query(User).filter(User.id == user_id).first()
    return user