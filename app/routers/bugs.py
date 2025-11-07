"""
Router for bug operations.
"""
from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.schemas import BugCreate, BugUpdate, BugResponse, DuplicateCheckResponse
from app.db.models import User, Bug, BugStatus
from app.core.security import get_current_active_user, get_current_admin_user
from app.core.response import APIResponse, PaginatedResponse, create_success_response, create_paginated_response
from app.core.exceptions import NotFoundError, AuthorizationError
from app.repositories.bugs import BugRepository
from app.services.duplicates import DuplicateDetectionService
from app.services.notifications import NotificationService
from app.core.config import settings

router = APIRouter(prefix="/bugs", tags=["bugs"])


@router.post("/", response_model=APIResponse[BugResponse], status_code=status.HTTP_201_CREATED)
def create_bug(
    bug_data: BugCreate,
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a new bug report."""
    bug_repo = BugRepository(db)
    duplicate_service = DuplicateDetectionService(bug_repo)
    notification_service = NotificationService(db)
    
    # Check for duplicates
    is_duplicate, similar_bugs = duplicate_service.check_duplicate(
        bug_data.title,
        bug_data.description
    )
    
    duplicate_of = None
    status_value = BugStatus.OPEN
    
    if is_duplicate and similar_bugs:
        # Get the most similar bug
        most_similar_bug, similarity_score = duplicate_service.find_most_similar(similar_bugs)
        if most_similar_bug and similarity_score >= settings.SIMILARITY_THRESHOLD:
            duplicate_of = most_similar_bug.bug_id
            status_value = BugStatus.DUPLICATE
            # Notify about duplicate (will be set after bug creation)
    
    # Create bug
    bug = bug_repo.create(
        user_id=current_user.user_id,
        title=bug_data.title,
        description=bug_data.description,
        severity=bug_data.severity,
        priority=bug_data.priority,
        environment=bug_data.environment,
        steps_to_reproduce=bug_data.steps_to_reproduce,
        expected_behavior=bug_data.expected_behavior,
        actual_behavior=bug_data.actual_behavior,
        external_id=bug_data.external_id,
        tag_names=bug_data.tag_names
    )
    
    # Update duplicate_of after creation
    if duplicate_of:
        bug = bug_repo.update(bug, duplicate_of=duplicate_of, status=status_value)
        notification_service.notify_duplicate_detected(bug.bug_id, duplicate_of)
    
    # Notify about similar bugs
    if similar_bugs and not is_duplicate:
        similar_bug_ids = [bug_item[0].bug_id for bug_item in similar_bugs[:5]]  # Top 5 similar
        notification_service.notify_similar_bug_submitted(bug.bug_id, similar_bug_ids)
    
    message = "Bug created successfully"
    if is_duplicate:
        message = f"Bug created and marked as duplicate of Bug #{duplicate_of}"
    
    return create_success_response(
        data=bug,
        message=message,
        path=str(request.url.path)
    )


@router.get("/{bug_id}", response_model=APIResponse[BugResponse], status_code=status.HTTP_200_OK)
def get_bug(
    bug_id: int,
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get a bug by ID."""
    bug_repo = BugRepository(db)
    bug = bug_repo.get_by_id(bug_id)
    
    if not bug:
        raise NotFoundError(
            message="Bug not found",
            errors=[{"field": "bug_id", "message": f"Bug with ID {bug_id} does not exist"}]
        )
    
    return create_success_response(
        data=bug,
        message="Bug retrieved successfully",
        path=str(request.url.path)
    )


@router.put("/{bug_id}", response_model=APIResponse[BugResponse], status_code=status.HTTP_200_OK)
def update_bug(
    bug_id: int,
    bug_data: BugUpdate,
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update a bug."""
    bug_repo = BugRepository(db)
    bug = bug_repo.get_by_id(bug_id)
    notification_service = NotificationService(db)
    
    if not bug:
        raise NotFoundError(
            message="Bug not found",
            errors=[{"field": "bug_id", "message": f"Bug with ID {bug_id} does not exist"}]
        )
    
    # Check permissions (users can only update their own bugs, unless admin)
    if bug.user_id != current_user.user_id and current_user.role != "admin":
        raise AuthorizationError(
            message="Not authorized to update this bug",
            errors=[{"field": "permissions", "message": "You can only update bugs you created"}]
        )
    
    # Prepare update data
    update_dict = bug_data.dict(exclude_unset=True, exclude={"tag_names"})
    
    # Handle tag_names separately
    if bug_data.tag_names is not None:
        update_dict["tag_names"] = bug_data.tag_names
    
    # Check for duplicates if title or description changed
    if bug_data.title or bug_data.description:
        duplicate_service = DuplicateDetectionService(bug_repo)
        title = bug_data.title or bug.title
        description = bug_data.description or bug.description
        
        is_duplicate, similar_bugs = duplicate_service.check_duplicate(
            title,
            description,
            exclude_bug_id=bug_id
        )
        
        if is_duplicate and similar_bugs:
            most_similar_bug, similarity_score = duplicate_service.find_most_similar(similar_bugs)
            if most_similar_bug and similarity_score >= settings.SIMILARITY_THRESHOLD:
                update_dict["duplicate_of"] = most_similar_bug.bug_id
                update_dict["status"] = BugStatus.DUPLICATE
    
    # Update bug
    bug = bug_repo.update(bug, **update_dict)
    
    # Notify subscribers
    notification_service.notify_bug_updated(bug_id)
    
    return create_success_response(
        data=bug,
        message="Bug updated successfully",
        path=str(request.url.path)
    )


@router.delete("/{bug_id}", response_model=APIResponse[dict], status_code=status.HTTP_200_OK)
def delete_bug(
    bug_id: int,
    request: Request,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Delete a bug (admin only)."""
    bug_repo = BugRepository(db)
    bug = bug_repo.get_by_id(bug_id)
    
    if not bug:
        raise NotFoundError(
            message="Bug not found",
            errors=[{"field": "bug_id", "message": f"Bug with ID {bug_id} does not exist"}]
        )
    
    success = bug_repo.delete(bug_id)
    
    if not success:
        raise NotFoundError(
            message="Bug not found",
            errors=[{"field": "bug_id", "message": f"Bug with ID {bug_id} does not exist"}]
        )
    
    return create_success_response(
        data={"bug_id": bug_id},
        message="Bug deleted successfully",
        path=str(request.url.path)
    )


@router.post("/{bug_id}/check-duplicate", response_model=APIResponse[DuplicateCheckResponse], status_code=status.HTTP_200_OK)
def check_duplicate(
    bug_id: int,
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Check if a bug is a duplicate."""
    bug_repo = BugRepository(db)
    duplicate_service = DuplicateDetectionService(bug_repo)
    
    bug = bug_repo.get_by_id(bug_id)
    if not bug:
        raise NotFoundError(
            message="Bug not found",
            errors=[{"field": "bug_id", "message": f"Bug with ID {bug_id} does not exist"}]
        )
    
    is_duplicate, similar_bugs = duplicate_service.check_duplicate(
        bug.title,
        bug.description,
        exclude_bug_id=bug_id
    )
    
    # Convert to response format
    similar_bugs_response = []
    max_similarity = 0.0
    
    for similar_bug, similarity_score in similar_bugs:
        similar_bugs_response.append(similar_bug)
        if similarity_score > max_similarity:
            max_similarity = similarity_score
    
    duplicate_check = DuplicateCheckResponse(
        is_duplicate=is_duplicate,
        similarity_score=max_similarity,
        similar_bugs=similar_bugs_response
    )
    
    return create_success_response(
        data=duplicate_check,
        message="Duplicate check completed",
        path=str(request.url.path)
    )


@router.get("/", response_model=PaginatedResponse[BugResponse], status_code=status.HTTP_200_OK)
def list_bugs(
    request: Request,
    page: int = 1,
    page_size: int = 20,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """List all bugs with pagination."""
    from app.db.schemas import BugSearchRequest
    
    bug_repo = BugRepository(db)
    search_request = BugSearchRequest(page=page, page_size=min(page_size, settings.MAX_PAGE_SIZE))
    
    bugs, total = bug_repo.search(search_request)
    
    return create_paginated_response(
        items=bugs,
        page=page,
        page_size=search_request.page_size,
        total=total,
        message="Bugs retrieved successfully",
        path=str(request.url.path)
    )
