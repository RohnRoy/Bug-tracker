"""
Main FastAPI application for Bug Knowledge System.
"""
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import ValidationError

from app.core.config import settings
from app.core.exceptions import BaseAPIException
from app.core.response import create_error_response, ErrorDetail
from app.routers import auth, bugs, search, tags, reports, subscriptions

# Create FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="A comprehensive bug knowledge system for documenting and managing bugs",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/v1")
app.include_router(bugs.router, prefix="/api/v1")
app.include_router(search.router, prefix="/api/v1")
app.include_router(tags.router, prefix="/api/v1")
app.include_router(reports.router, prefix="/api/v1")
app.include_router(subscriptions.router, prefix="/api/v1")


@app.get("/")
async def root(request: Request):
    """Root endpoint."""
    from app.core.response import create_success_response
    return create_success_response(
        data={
            "message": "Welcome to Bug Knowledge System API",
            "version": settings.APP_VERSION,
            "docs": "/api/docs"
        },
        message="API is running",
        path=str(request.url.path)
    )


@app.get("/health")
async def health_check(request: Request):
    """Health check endpoint."""
    from app.core.response import create_success_response
    return create_success_response(
        data={"status": "healthy"},
        message="Service is healthy",
        path=str(request.url.path)
    )


@app.exception_handler(BaseAPIException)
async def api_exception_handler(request: Request, exc: BaseAPIException):
    """Handle custom API exceptions."""
    error_details = None
    if exc.errors:
        error_details = []
        for error in exc.errors:
            if isinstance(error, dict):
                error_details.append(
                    ErrorDetail(
                        field=error.get("field"),
                        message=error.get("message", str(error)),
                        code=error.get("code")
                    )
                )
            else:
                error_details.append(ErrorDetail(message=str(error)))
    
    error_response = create_error_response(
        message=exc.message,
        status_code=exc.status_code,
        errors=error_details,
        path=str(request.url.path)
    )
    return JSONResponse(
        status_code=exc.status_code,
        content=error_response.dict()
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle request validation errors."""
    errors = []
    for error in exc.errors():
        errors.append(
            ErrorDetail(
                field=".".join(str(loc) for loc in error.get("loc", [])),
                message=error.get("msg", "Validation error"),
                code=error.get("type")
            )
        )
    
    error_response = create_error_response(
        message="Validation error",
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        errors=errors,
        path=str(request.url.path)
    )
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=error_response.dict()
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler for unhandled exceptions."""
    import traceback
    
    # Log the exception in production
    if settings.DEBUG:
        traceback.print_exc()
    
    error_response = create_error_response(
        message="An unexpected error occurred",
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        path=str(request.url.path)
    )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=error_response.dict()
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )

