"""
Router for bug search operations.
"""
from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.schemas import BugSearchRequest, BugResponse
from app.db.models import User, BugStatus
from app.core.security import get_current_active_user
from app.core.response import PaginatedResponse, create_paginated_response
from app.core.exceptions import ValidationError
from app.repositories.bugs import BugRepository
from app.core.config import settings

router = APIRouter(prefix="/search", tags=["search"])


@router.post("/bugs", response_model=PaginatedResponse[BugResponse], status_code=status.HTTP_200_OK)
def search_bugs(
    search_request: BugSearchRequest,
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Search for bugs with various filters."""
    bug_repo = BugRepository(db)
    
    # Enforce max page size
    if search_request.page_size > settings.MAX_PAGE_SIZE:
        search_request.page_size = settings.MAX_PAGE_SIZE
    
    bugs, total = bug_repo.search(search_request)
    
    return create_paginated_response(
        items=bugs,
        page=search_request.page,
        page_size=search_request.page_size,
        total=total,
        message="Search completed successfully",
        path=str(request.url.path)
    )


@router.get("/bugs", response_model=PaginatedResponse[BugResponse], status_code=status.HTTP_200_OK)
def search_bugs_get(
    request: Request,
    query: str = None,
    status_param: str = None,
    severity: str = None,
    priority: str = None,
    page: int = 1,
    page_size: int = 20,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Search for bugs using GET method with query parameters."""
    bug_repo = BugRepository(db)
    
    # Convert status string to enum
    status_enum = None
    if status_param:
        try:
            status_enum = BugStatus(status_param.lower())
        except ValueError:
            raise ValidationError(
                message=f"Invalid status: {status_param}",
                errors=[{"field": "status", "message": f"Status must be one of: {', '.join([s.value for s in BugStatus])}"}]
            )
    
    search_request = BugSearchRequest(
        query=query,
        status=status_enum,
        severity=severity,
        priority=priority,
        page=page,
        page_size=min(page_size, settings.MAX_PAGE_SIZE)
    )
    
    bugs, total = bug_repo.search(search_request)
    
    return create_paginated_response(
        items=bugs,
        page=page,
        page_size=search_request.page_size,
        total=total,
        message="Search completed successfully",
        path=str(request.url.path)
    )
