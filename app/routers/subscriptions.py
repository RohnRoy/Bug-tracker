"""
Router for subscription operations.
"""
from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.orm import Session
from typing import List

from app.db.database import get_db
from app.db.schemas import SubscriptionCreate, SubscriptionResponse
from app.db.models import User, Subscription
from app.core.security import get_current_active_user
from app.core.response import APIResponse, create_success_response
from app.core.exceptions import ValidationError, NotFoundError, ConflictError
from app.repositories.bugs import BugRepository, TagRepository

router = APIRouter(prefix="/subscriptions", tags=["subscriptions"])


@router.post("/", response_model=APIResponse[SubscriptionResponse], status_code=status.HTTP_201_CREATED)
def create_subscription(
    subscription_data: SubscriptionCreate,
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a new subscription."""
    # Validate that either bug_id or tag_id is provided, but not both
    if not subscription_data.bug_id and not subscription_data.tag_id:
        raise ValidationError(
            message="Either bug_id or tag_id must be provided",
            errors=[{"field": "subscription", "message": "Must subscribe to either a bug or a tag"}]
        )
    
    if subscription_data.bug_id and subscription_data.tag_id:
        raise ValidationError(
            message="Cannot subscribe to both bug and tag at the same time",
            errors=[{"field": "subscription", "message": "Provide either bug_id or tag_id, not both"}]
        )
    
    # Validate bug exists
    if subscription_data.bug_id:
        bug_repo = BugRepository(db)
        bug = bug_repo.get_by_id(subscription_data.bug_id)
        if not bug:
            raise NotFoundError(
                message="Bug not found",
                errors=[{"field": "bug_id", "message": f"Bug with ID {subscription_data.bug_id} does not exist"}]
            )
    
    # Validate tag exists
    if subscription_data.tag_id:
        tag_repo = TagRepository(db)
        tag = tag_repo.get_by_id(subscription_data.tag_id)
        if not tag:
            raise NotFoundError(
                message="Tag not found",
                errors=[{"field": "tag_id", "message": f"Tag with ID {subscription_data.tag_id} does not exist"}]
            )
    
    # Check if subscription already exists
    existing = db.query(Subscription).filter(
        Subscription.user_id == current_user.user_id,
        Subscription.bug_id == subscription_data.bug_id,
        Subscription.tag_id == subscription_data.tag_id
    ).first()
    
    if existing:
        raise ConflictError(
            message="Subscription already exists",
            errors=[{"field": "subscription", "message": "You are already subscribed to this"}]
        )
    
    # Create subscription
    subscription = Subscription(
        user_id=current_user.user_id,
        bug_id=subscription_data.bug_id,
        tag_id=subscription_data.tag_id,
        notify_on_update=subscription_data.notify_on_update,
        notify_on_duplicate=subscription_data.notify_on_duplicate
    )
    db.add(subscription)
    db.commit()
    db.refresh(subscription)
    
    return create_success_response(
        data=subscription,
        message="Subscription created successfully",
        path=str(request.url.path)
    )


@router.get("/", response_model=APIResponse[List[SubscriptionResponse]], status_code=status.HTTP_200_OK)
def list_subscriptions(
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """List all subscriptions for the current user."""
    subscriptions = db.query(Subscription).filter(
        Subscription.user_id == current_user.user_id
    ).all()
    return create_success_response(
        data=subscriptions,
        message="Subscriptions retrieved successfully",
        path=str(request.url.path)
    )


@router.get("/{subscription_id}", response_model=APIResponse[SubscriptionResponse], status_code=status.HTTP_200_OK)
def get_subscription(
    subscription_id: int,
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get a subscription by ID."""
    subscription = db.query(Subscription).filter(
        Subscription.subscription_id == subscription_id,
        Subscription.user_id == current_user.user_id
    ).first()
    
    if not subscription:
        raise NotFoundError(
            message="Subscription not found",
            errors=[{"field": "subscription_id", "message": f"Subscription with ID {subscription_id} does not exist"}]
        )
    
    return create_success_response(
        data=subscription,
        message="Subscription retrieved successfully",
        path=str(request.url.path)
    )


@router.delete("/{subscription_id}", response_model=APIResponse[dict], status_code=status.HTTP_200_OK)
def delete_subscription(
    subscription_id: int,
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Delete a subscription."""
    subscription = db.query(Subscription).filter(
        Subscription.subscription_id == subscription_id,
        Subscription.user_id == current_user.user_id
    ).first()
    
    if not subscription:
        raise NotFoundError(
            message="Subscription not found",
            errors=[{"field": "subscription_id", "message": f"Subscription with ID {subscription_id} does not exist"}]
        )
    
    db.delete(subscription)
    db.commit()
    
    return create_success_response(
        data={"subscription_id": subscription_id},
        message="Subscription deleted successfully",
        path=str(request.url.path)
    )
