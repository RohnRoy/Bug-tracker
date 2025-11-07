"""
Router for bug reports and analytics.
"""
from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta

from app.db.database import get_db
from app.db.schemas import BugStatsResponse, BugTrendResponse
from app.db.models import User, Bug, BugStatus
from app.core.security import get_current_active_user
from app.core.response import APIResponse, create_success_response
from app.core.exceptions import ValidationError

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/stats", response_model=APIResponse[BugStatsResponse], status_code=status.HTTP_200_OK)
def get_bug_stats(
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get bug statistics."""
    # Total bugs
    total_bugs = db.query(func.count(Bug.bug_id)).scalar()
    
    # Bugs by status
    bugs_by_status = db.query(
        Bug.status, func.count(Bug.bug_id)
    ).group_by(Bug.status).all()
    
    status_dict = {status.value: count for status, count in bugs_by_status}
    
    # Bugs by severity
    bugs_by_severity = db.query(
        Bug.severity, func.count(Bug.bug_id)
    ).filter(Bug.severity.isnot(None)).group_by(Bug.severity).all()
    
    severity_dict = {severity: count for severity, count in bugs_by_severity}
    
    # Bugs by priority
    bugs_by_priority = db.query(
        Bug.priority, func.count(Bug.bug_id)
    ).filter(Bug.priority.isnot(None)).group_by(Bug.priority).all()
    
    priority_dict = {priority: count for priority, count in bugs_by_priority}
    
    # Recent bugs (last 10)
    recent_bugs = db.query(Bug).order_by(Bug.created_at.desc()).limit(10).all()
    
    stats = BugStatsResponse(
        total_bugs=total_bugs,
        open_bugs=status_dict.get(BugStatus.OPEN.value, 0),
        in_progress_bugs=status_dict.get(BugStatus.IN_PROGRESS.value, 0),
        resolved_bugs=status_dict.get(BugStatus.RESOLVED.value, 0),
        closed_bugs=status_dict.get(BugStatus.CLOSED.value, 0),
        duplicate_bugs=status_dict.get(BugStatus.DUPLICATE.value, 0),
        bugs_by_severity=severity_dict,
        bugs_by_priority=priority_dict,
        bugs_by_status=status_dict,
        recent_bugs=recent_bugs
    )
    
    return create_success_response(
        data=stats,
        message="Bug statistics retrieved successfully",
        path=str(request.url.path)
    )


@router.get("/trends", response_model=APIResponse[BugTrendResponse], status_code=status.HTTP_200_OK)
def get_bug_trends(
    request: Request,
    period: str = "month",  # day, week, month
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get bug trends over time."""
    if period not in ["day", "week", "month"]:
        raise ValidationError(
            message="Invalid period parameter",
            errors=[{"field": "period", "message": "Period must be 'day', 'week', or 'month'"}]
        )
    
    # Calculate date range
    end_date = datetime.utcnow()
    if period == "day":
        start_date = end_date - timedelta(days=30)
    elif period == "week":
        start_date = end_date - timedelta(weeks=12)
    else:  # month
        start_date = end_date - timedelta(days=365)
    
    # Query bugs grouped by date
    if period == "day":
        trends = db.query(
            func.date(Bug.created_at).label('date'),
            func.count(Bug.bug_id).label('count')
        ).filter(
            Bug.created_at >= start_date
        ).group_by(
            func.date(Bug.created_at)
        ).order_by(
            func.date(Bug.created_at)
        ).all()
    elif period == "week":
        # Use date_trunc for week
        trends = db.query(
            func.date_trunc('week', Bug.created_at).label('week'),
            func.count(Bug.bug_id).label('count')
        ).filter(
            Bug.created_at >= start_date
        ).group_by(
            func.date_trunc('week', Bug.created_at)
        ).order_by(
            func.date_trunc('week', Bug.created_at)
        ).all()
    else:  # month
        # Use date_trunc for month
        trends = db.query(
            func.date_trunc('month', Bug.created_at).label('month'),
            func.count(Bug.bug_id).label('count')
        ).filter(
            Bug.created_at >= start_date
        ).group_by(
            func.date_trunc('month', Bug.created_at)
        ).order_by(
            func.date_trunc('month', Bug.created_at)
        ).all()
    
    # Format data
    trend_data = []
    for trend in trends:
        date_value = trend[0]
        count = trend[1]
        # Format date based on period
        if period == "day":
            date_key = date_value.strftime("%Y-%m-%d") if hasattr(date_value, 'strftime') else str(date_value)
        elif period == "week":
            date_key = date_value.strftime("%Y-W%U") if hasattr(date_value, 'strftime') else str(date_value)
        else:  # month
            date_key = date_value.strftime("%Y-%m") if hasattr(date_value, 'strftime') else str(date_value)
        trend_data.append({"date": date_key, "count": count})
    
    trend_response = BugTrendResponse(
        period=period,
        data=trend_data
    )
    
    return create_success_response(
        data=trend_response,
        message="Bug trends retrieved successfully",
        path=str(request.url.path)
    )
