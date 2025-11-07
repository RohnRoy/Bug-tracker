"""
Router for tag operations.
"""
from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.orm import Session
from typing import List

from app.db.database import get_db
from app.db.schemas import TagCreate, TagResponse
from app.db.models import User
from app.core.security import get_current_active_user
from app.core.response import APIResponse, create_success_response
from app.core.exceptions import ConflictError, NotFoundError
from app.repositories.bugs import TagRepository

router = APIRouter(prefix="/tags", tags=["tags"])


@router.post("/", response_model=APIResponse[TagResponse], status_code=status.HTTP_201_CREATED)
def create_tag(
    tag_data: TagCreate,
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a new tag."""
    tag_repo = TagRepository(db)
    
    # Check if tag already exists
    existing_tag = tag_repo.get_by_name(tag_data.tag_name)
    if existing_tag:
        raise ConflictError(
            message="Tag already exists",
            errors=[{"field": "tag_name", "message": f"Tag '{tag_data.tag_name}' already exists"}]
        )
    
    tag = tag_repo.create(tag_data.tag_name)
    return create_success_response(
        data=tag,
        message="Tag created successfully",
        path=str(request.url.path)
    )


@router.get("/", response_model=APIResponse[List[TagResponse]], status_code=status.HTTP_200_OK)
def list_tags(
    request: Request,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """List all tags."""
    tag_repo = TagRepository(db)
    tags = tag_repo.get_all(limit=limit)
    return create_success_response(
        data=tags,
        message="Tags retrieved successfully",
        path=str(request.url.path)
    )


@router.get("/popular", response_model=APIResponse[List[TagResponse]], status_code=status.HTTP_200_OK)
def get_popular_tags(
    request: Request,
    limit: int = 20,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get most popular tags."""
    tag_repo = TagRepository(db)
    popular_tags = tag_repo.get_popular_tags(limit=limit)
    # Extract Tag objects from tuples
    tags = [tag_tuple[0] for tag_tuple in popular_tags]
    return create_success_response(
        data=tags,
        message="Popular tags retrieved successfully",
        path=str(request.url.path)
    )


@router.get("/{tag_id}", response_model=APIResponse[TagResponse], status_code=status.HTTP_200_OK)
def get_tag(
    tag_id: int,
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get a tag by ID."""
    tag_repo = TagRepository(db)
    tag = tag_repo.get_by_id(tag_id)
    
    if not tag:
        raise NotFoundError(
            message="Tag not found",
            errors=[{"field": "tag_id", "message": f"Tag with ID {tag_id} does not exist"}]
        )
    
    return create_success_response(
        data=tag,
        message="Tag retrieved successfully",
        path=str(request.url.path)
    )
