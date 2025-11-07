"""
Authentication router for user registration and login.
"""
from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.orm import Session
from datetime import timedelta

from app.db.database import get_db
from app.db.schemas import UserCreate, UserResponse, Token, LoginRequest
from app.core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    get_current_active_user
)
from app.core.config import settings
from app.core.response import APIResponse, create_success_response
from app.core.exceptions import ConflictError, AuthenticationError
from app.repositories.bugs import UserRepository
from app.db.models import User

router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/register", response_model=APIResponse[UserResponse], status_code=status.HTTP_201_CREATED)
def register(user_data: UserCreate, request: Request, db: Session = Depends(get_db)):
    """Register a new user."""
    user_repo = UserRepository(db)
    
    # Check if username already exists
    if user_repo.get_by_username(user_data.username):
        raise ConflictError(
            message="Username already registered",
            errors=[{"field": "username", "message": "This username is already taken"}]
        )
    
    # Check if email already exists
    if user_repo.get_by_email(user_data.email):
        raise ConflictError(
            message="Email already registered",
            errors=[{"field": "email", "message": "This email is already registered"}]
        )
    
    # Create user
    password_hash = get_password_hash(user_data.password)
    user = user_repo.create(
        username=user_data.username,
        email=user_data.email,
        password_hash=password_hash,
        full_name=user_data.full_name
    )
    
    return create_success_response(
        data=user,
        message="User registered successfully",
        path=str(request.url.path)
    )


@router.post("/login", response_model=APIResponse[Token], status_code=status.HTTP_200_OK)
def login(login_data: LoginRequest, request: Request, db: Session = Depends(get_db)):
    """Login and get access token."""
    user_repo = UserRepository(db)
    user = user_repo.get_by_username(login_data.username)
    
    if not user or not verify_password(login_data.password, user.password_hash):
        raise AuthenticationError(
            message="Incorrect username or password",
            errors=[{"field": "credentials", "message": "Invalid username or password"}]
        )
    
    if not user.is_active:
        raise AuthenticationError(
            message="Account is inactive",
            errors=[{"field": "account", "message": "Your account has been deactivated"}]
        )
    
    # Create access token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username},
        expires_delta=access_token_expires
    )
    
    token_data = {"access_token": access_token, "token_type": "bearer"}
    
    return create_success_response(
        data=token_data,
        message="Login successful",
        path=str(request.url.path)
    )


@router.get("/me", response_model=APIResponse[UserResponse], status_code=status.HTTP_200_OK)
def get_current_user_info(
    request: Request,
    current_user: User = Depends(get_current_active_user)
):
    """Get current user information."""
    return create_success_response(
        data=current_user,
        message="User information retrieved successfully",
        path=str(request.url.path)
    )

