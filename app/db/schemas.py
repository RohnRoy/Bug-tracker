"""
Pydantic schemas for request/response validation.
"""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime
from app.db.models import BugStatus, UserRole


# User Schemas
class UserBase(BaseModel):
    """Base user schema."""
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    full_name: Optional[str] = None


class UserCreate(UserBase):
    """Schema for user creation."""
    password: str = Field(..., min_length=8)


class UserUpdate(BaseModel):
    """Schema for user update."""
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    is_active: Optional[bool] = None


class UserResponse(UserBase):
    """Schema for user response."""
    user_id: int
    is_active: bool
    role: UserRole
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# Auth Schemas
class Token(BaseModel):
    """Token response schema."""
    access_token: str
    token_type: str


class TokenData(BaseModel):
    """Token data schema."""
    username: Optional[str] = None


class LoginRequest(BaseModel):
    """Login request schema."""
    username: str
    password: str


# Tag Schemas
class TagBase(BaseModel):
    """Base tag schema."""
    tag_name: str = Field(..., min_length=1, max_length=50)


class TagCreate(TagBase):
    """Schema for tag creation."""
    pass


class TagResponse(TagBase):
    """Schema for tag response."""
    tag_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


# Bug Schemas
class BugBase(BaseModel):
    """Base bug schema."""
    title: str = Field(..., min_length=1, max_length=200)
    description: str = Field(..., min_length=1)
    severity: Optional[str] = None
    priority: Optional[str] = None
    environment: Optional[str] = None
    steps_to_reproduce: Optional[str] = None
    expected_behavior: Optional[str] = None
    actual_behavior: Optional[str] = None
    external_id: Optional[str] = None


class BugCreate(BugBase):
    """Schema for bug creation."""
    tag_names: Optional[List[str]] = []


class BugUpdate(BaseModel):
    """Schema for bug update."""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, min_length=1)
    status: Optional[BugStatus] = None
    severity: Optional[str] = None
    priority: Optional[str] = None
    environment: Optional[str] = None
    steps_to_reproduce: Optional[str] = None
    expected_behavior: Optional[str] = None
    actual_behavior: Optional[str] = None
    external_id: Optional[str] = None
    duplicate_of: Optional[int] = None
    tag_names: Optional[List[str]] = None


class BugResponse(BugBase):
    """Schema for bug response."""
    bug_id: int
    user_id: int
    status: BugStatus
    duplicate_of: Optional[int] = None
    created_at: datetime
    updated_at: datetime
    reporter: UserResponse
    tags: List[TagResponse] = []
    
    class Config:
        from_attributes = True


class BugListResponse(BaseModel):
    """Schema for bug list response."""
    bugs: List[BugResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


# Search Schemas
class BugSearchRequest(BaseModel):
    """Schema for bug search request."""
    query: Optional[str] = None
    status: Optional[BugStatus] = None
    severity: Optional[str] = None
    priority: Optional[str] = None
    tag_names: Optional[List[str]] = None
    user_id: Optional[int] = None
    created_after: Optional[datetime] = None
    created_before: Optional[datetime] = None
    page: int = Field(1, ge=1)
    page_size: int = Field(20, ge=1, le=100)


# Duplicate Detection Schemas
class DuplicateCheckResponse(BaseModel):
    """Schema for duplicate check response."""
    is_duplicate: bool
    similarity_score: float
    similar_bugs: List[BugResponse] = []


# Subscription Schemas
class SubscriptionBase(BaseModel):
    """Base subscription schema."""
    notify_on_update: bool = True
    notify_on_duplicate: bool = True


class SubscriptionCreate(SubscriptionBase):
    """Schema for subscription creation."""
    bug_id: Optional[int] = None
    tag_id: Optional[int] = None


class SubscriptionResponse(SubscriptionBase):
    """Schema for subscription response."""
    subscription_id: int
    user_id: int
    bug_id: Optional[int] = None
    tag_id: Optional[int] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


# Report Schemas
class BugStatsResponse(BaseModel):
    """Schema for bug statistics response."""
    total_bugs: int
    open_bugs: int
    in_progress_bugs: int
    resolved_bugs: int
    closed_bugs: int
    duplicate_bugs: int
    bugs_by_severity: dict
    bugs_by_priority: dict
    bugs_by_status: dict
    recent_bugs: List[BugResponse] = []


class BugTrendResponse(BaseModel):
    """Schema for bug trend response."""
    period: str  # day, week, month
    data: List[dict]  # [{date: str, count: int}]

