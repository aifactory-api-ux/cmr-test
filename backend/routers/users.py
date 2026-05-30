"""Users router with CRUD endpoints."""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from backend.db import get_db
from backend.models import User
from backend.schemas import UserBase, UserCreate, User as UserSchema
from backend.auth import hash_password_bcrypt
from backend.dependencies import get_current_user_required
from backend.shared.utils import generate_uuid, now_utc
from backend.dependencies import require_admin


router = APIRouter(prefix="/api/users", tags=["users"])


@router.get("", response_model=list[UserBase])
async def list_users(
    page: int = 1,
    page_size: int = 10,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_required)
):
    """List all users with pagination."""
    offset = (page - 1) * page_size
    users = db.query(User).offset(offset).limit(page_size).all()
    return [
        UserBase(
            id=user.id,
            name=user.name,
            email=user.email,
            created_at=user.created_at
        )
        for user in users
    ]


@router.post("", response_model=UserBase, status_code=status.HTTP_201_CREATED)
async def create_user(
    user_create: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Create a new user (admin only)."""
    existing_user = db.query(User).filter(User.email == user_create.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    password_hash = hash_password_bcrypt(user_create.password)
    
    new_user = User(
        id=generate_uuid(),
        name=user_create.name,
        email=user_create.email,
        password_hash=password_hash,
        created_at=now_utc()
    )
    
    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    return UserBase(
        id=new_user.id,
        name=new_user.name,
        email=new_user.email,
        created_at=new_user.created_at
    )


@router.get("/me", response_model=UserBase)
async def get_current_user_info(
    current_user: User = Depends(get_current_user_required)
):
    """Get current user information."""
    return UserBase(
        id=current_user.id,
        name=current_user.name,
        email=current_user.email,
        created_at=current_user.created_at
    )


@router.get("/{user_id}", response_model=UserBase)
async def get_user(
    user_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_required)
):
    """Get a specific user by ID."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return UserBase(
        id=user.id,
        name=user.name,
        email=user.email,
        created_at=user.created_at
    )


@router.put("/{user_id}", response_model=UserBase)
async def update_user(
    user_id: str,
    user_update: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Update a user (admin only)."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    existing_user = db.query(User).filter(
        User.email == user_update.email,
        User.id != user_id
    ).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    user.name = user_update.name
    user.email = user_update.email
    user.password_hash = hash_password_bcrypt(user_update.password)
    
    try:
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    return UserBase(
        id=user.id,
        name=user.name,
        email=user.email,
        created_at=user.created_at
    )


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Delete a user (admin only)."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    if user.id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete your own user"
        )
    
    db.delete(user)
    db.commit()