"""
Custom exceptions for the application.
"""
from fastapi import status


class BaseAPIException(Exception):
    """Base exception for API errors."""
    def __init__(self, message: str, status_code: int = status.HTTP_400_BAD_REQUEST, errors: list = None):
        self.message = message
        self.status_code = status_code
        self.errors = errors or []
        super().__init__(self.message)


class NotFoundError(BaseAPIException):
    """Exception for resource not found."""
    def __init__(self, message: str = "Resource not found", errors: list = None):
        super().__init__(
            message=message,
            status_code=status.HTTP_404_NOT_FOUND,
            errors=errors
        )


class ValidationError(BaseAPIException):
    """Exception for validation errors."""
    def __init__(self, message: str = "Validation error", errors: list = None):
        super().__init__(
            message=message,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            errors=errors
        )


class AuthenticationError(BaseAPIException):
    """Exception for authentication errors."""
    def __init__(self, message: str = "Authentication failed", errors: list = None):
        super().__init__(
            message=message,
            status_code=status.HTTP_401_UNAUTHORIZED,
            errors=errors
        )


class AuthorizationError(BaseAPIException):
    """Exception for authorization errors."""
    def __init__(self, message: str = "Not authorized", errors: list = None):
        super().__init__(
            message=message,
            status_code=status.HTTP_403_FORBIDDEN,
            errors=errors
        )


class ConflictError(BaseAPIException):
    """Exception for conflict errors (e.g., duplicate resources)."""
    def __init__(self, message: str = "Resource conflict", errors: list = None):
        super().__init__(
            message=message,
            status_code=status.HTTP_409_CONFLICT,
            errors=errors
        )


class InternalServerError(BaseAPIException):
    """Exception for internal server errors."""
    def __init__(self, message: str = "Internal server error", errors: list = None):
        super().__init__(
            message=message,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            errors=errors
        )

