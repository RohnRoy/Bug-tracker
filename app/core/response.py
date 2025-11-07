"""
Standard API response structure for consistent API responses.
"""
from typing import Optional, Generic, TypeVar, Any, Dict, List
from pydantic import BaseModel, Field
from datetime import datetime

T = TypeVar('T')


class APIResponse(BaseModel, Generic[T]):
    """Standard API response structure."""
    success: bool = Field(..., description="Indicates if the request was successful")
    message: str = Field(..., description="Human-readable message")
    data: Optional[T] = Field(None, description="Response data")
    errors: Optional[List[Dict[str, Any]]] = Field(None, description="List of errors if any")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Response timestamp")
    path: Optional[str] = Field(None, description="API endpoint path")


class ErrorDetail(BaseModel):
    """Error detail structure."""
    field: Optional[str] = Field(None, description="Field name where error occurred")
    message: str = Field(..., description="Error message")
    code: Optional[str] = Field(None, description="Error code")


class ErrorResponse(BaseModel):
    """Standard error response structure."""
    success: bool = Field(False, description="Always false for error responses")
    message: str = Field(..., description="Error message")
    errors: Optional[List[ErrorDetail]] = Field(None, description="Detailed error information")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Error timestamp")
    path: Optional[str] = Field(None, description="API endpoint path")
    status_code: int = Field(..., description="HTTP status code")


class PaginationMeta(BaseModel):
    """Pagination metadata."""
    page: int = Field(..., description="Current page number")
    page_size: int = Field(..., description="Number of items per page")
    total: int = Field(..., description="Total number of items")
    total_pages: int = Field(..., description="Total number of pages")
    has_next: bool = Field(..., description="Whether there is a next page")
    has_previous: bool = Field(..., description="Whether there is a previous page")


class PaginatedResponse(BaseModel, Generic[T]):
    """Paginated API response structure."""
    success: bool = Field(True, description="Indicates if the request was successful")
    message: str = Field(..., description="Human-readable message")
    data: List[T] = Field(..., description="List of items")
    pagination: PaginationMeta = Field(..., description="Pagination metadata")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Response timestamp")
    path: Optional[str] = Field(None, description="API endpoint path")


def create_success_response(
    data: Optional[T] = None,
    message: str = "Request successful",
    path: Optional[str] = None
) -> APIResponse[T]:
    """Create a successful API response."""
    return APIResponse(
        success=True,
        message=message,
        data=data,
        path=path
    )


def create_error_response(
    message: str,
    status_code: int = 400,
    errors: Optional[List[ErrorDetail]] = None,
    path: Optional[str] = None
) -> ErrorResponse:
    """Create an error API response."""
    return ErrorResponse(
        success=False,
        message=message,
        errors=errors,
        path=path,
        status_code=status_code
    )


def create_paginated_response(
    items: List[T],
    page: int,
    page_size: int,
    total: int,
    message: str = "Request successful",
    path: Optional[str] = None
) -> PaginatedResponse[T]:
    """Create a paginated API response."""
    total_pages = (total + page_size - 1) // page_size if page_size > 0 else 0
    return PaginatedResponse(
        success=True,
        message=message,
        data=items,
        pagination=PaginationMeta(
            page=page,
            page_size=page_size,
            total=total,
            total_pages=total_pages,
            has_next=page < total_pages,
            has_previous=page > 1
        ),
        path=path
    )

