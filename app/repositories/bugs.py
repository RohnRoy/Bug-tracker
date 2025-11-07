"""
Repository layer for bug and user data access.
"""
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_, func, desc
from typing import Optional, List
from datetime import datetime

from app.db.models import User, Bug, Tag, BugTag, BugStatus
from app.db.schemas import BugSearchRequest


class UserRepository:
    """Repository for user operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create(self, username: str, email: str, password_hash: str, full_name: Optional[str] = None) -> User:
        """Create a new user."""
        user = User(
            username=username,
            email=email,
            password_hash=password_hash,
            full_name=full_name
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user
    
    def get_by_id(self, user_id: int) -> Optional[User]:
        """Get user by ID."""
        return self.db.query(User).filter(User.user_id == user_id).first()
    
    def get_by_username(self, username: str) -> Optional[User]:
        """Get user by username."""
        return self.db.query(User).filter(User.username == username).first()
    
    def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email."""
        return self.db.query(User).filter(User.email == email).first()
    
    def update(self, user: User, **kwargs) -> User:
        """Update user."""
        for key, value in kwargs.items():
            if hasattr(user, key):
                setattr(user, key, value)
        self.db.commit()
        self.db.refresh(user)
        return user


class BugRepository:
    """Repository for bug operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create(
        self,
        user_id: int,
        title: str,
        description: str,
        severity: Optional[str] = None,
        priority: Optional[str] = None,
        environment: Optional[str] = None,
        steps_to_reproduce: Optional[str] = None,
        expected_behavior: Optional[str] = None,
        actual_behavior: Optional[str] = None,
        external_id: Optional[str] = None,
        tag_names: Optional[List[str]] = None
    ) -> Bug:
        """Create a new bug."""
        bug = Bug(
            user_id=user_id,
            title=title,
            description=description,
            severity=severity,
            priority=priority,
            environment=environment,
            steps_to_reproduce=steps_to_reproduce,
            expected_behavior=expected_behavior,
            actual_behavior=actual_behavior,
            external_id=external_id
        )
        self.db.add(bug)
        self.db.flush()
        
        # Add tags
        if tag_names:
            tag_repo = TagRepository(self.db)
            for tag_name in tag_names:
                tag = tag_repo.get_or_create(tag_name)
                bug_tag = BugTag(bug_id=bug.bug_id, tag_id=tag.tag_id)
                self.db.add(bug_tag)
        
        self.db.commit()
        self.db.refresh(bug)
        return bug
    
    def get_by_id(self, bug_id: int) -> Optional[Bug]:
        """Get bug by ID."""
        return self.db.query(Bug).filter(Bug.bug_id == bug_id).first()
    
    def update(self, bug: Bug, **kwargs) -> Bug:
        """Update bug."""
        tag_names = kwargs.pop("tag_names", None)
        
        for key, value in kwargs.items():
            if hasattr(bug, key) and value is not None:
                setattr(bug, key, value)
        
        # Update tags if provided
        if tag_names is not None:
            # Remove existing tags
            self.db.query(BugTag).filter(BugTag.bug_id == bug.bug_id).delete()
            # Add new tags
            if tag_names:
                tag_repo = TagRepository(self.db)
                for tag_name in tag_names:
                    tag = tag_repo.get_or_create(tag_name)
                    bug_tag = BugTag(bug_id=bug.bug_id, tag_id=tag.tag_id)
                    self.db.add(bug_tag)
        
        self.db.commit()
        self.db.refresh(bug)
        return bug
    
    def delete(self, bug_id: int) -> bool:
        """Delete bug."""
        bug = self.get_by_id(bug_id)
        if bug:
            self.db.delete(bug)
            self.db.commit()
            return True
        return False
    
    def search(self, search_request: BugSearchRequest) -> tuple[List[Bug], int]:
        """Search bugs with filters."""
        query = self.db.query(Bug)
        
        # Text search
        if search_request.query:
            search_term = f"%{search_request.query}%"
            query = query.filter(
                or_(
                    Bug.title.ilike(search_term),
                    Bug.description.ilike(search_term)
                )
            )
        
        # Status filter
        if search_request.status:
            query = query.filter(Bug.status == search_request.status)
        
        # Severity filter
        if search_request.severity:
            query = query.filter(Bug.severity == search_request.severity)
        
        # Priority filter
        if search_request.priority:
            query = query.filter(Bug.priority == search_request.priority)
        
        # User filter
        if search_request.user_id:
            query = query.filter(Bug.user_id == search_request.user_id)
        
        # Date filters
        if search_request.created_after:
            query = query.filter(Bug.created_at >= search_request.created_after)
        if search_request.created_before:
            query = query.filter(Bug.created_at <= search_request.created_before)
        
        # Tag filter
        if search_request.tag_names:
            tag_repo = TagRepository(self.db)
            tag_ids = []
            for tag_name in search_request.tag_names:
                tag = tag_repo.get_by_name(tag_name)
                if tag:
                    tag_ids.append(tag.tag_id)
            if tag_ids:
                query = query.join(BugTag).filter(BugTag.tag_id.in_(tag_ids))
            else:
                # No matching tags, return empty result
                return [], 0
        
        # Get total count
        total = query.count()
        
        # Apply pagination
        offset = (search_request.page - 1) * search_request.page_size
        bugs = query.order_by(desc(Bug.created_at)).offset(offset).limit(search_request.page_size).all()
        
        return bugs, total
    
    def get_all_by_user(self, user_id: int, limit: int = 100) -> List[Bug]:
        """Get all bugs by user."""
        return self.db.query(Bug).filter(Bug.user_id == user_id).order_by(desc(Bug.created_at)).limit(limit).all()
    
    def get_similar_bugs(self, description: str, title: str, limit: int = 10) -> List[Bug]:
        """Get bugs with similar descriptions or titles (for duplicate detection)."""
        # Basic similarity search using LIKE
        # In production, this could use vector similarity or ML models
        desc_term = f"%{description[:50]}%"  # Use first 50 chars for search
        title_term = f"%{title}%"
        
        return self.db.query(Bug).filter(
            or_(
                Bug.description.ilike(desc_term),
                Bug.title.ilike(title_term)
            )
        ).order_by(desc(Bug.created_at)).limit(limit).all()


class TagRepository:
    """Repository for tag operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create(self, tag_name: str) -> Tag:
        """Create a new tag."""
        tag = Tag(tag_name=tag_name)
        self.db.add(tag)
        self.db.commit()
        self.db.refresh(tag)
        return tag
    
    def get_by_id(self, tag_id: int) -> Optional[Tag]:
        """Get tag by ID."""
        return self.db.query(Tag).filter(Tag.tag_id == tag_id).first()
    
    def get_by_name(self, tag_name: str) -> Optional[Tag]:
        """Get tag by name."""
        return self.db.query(Tag).filter(Tag.tag_name == tag_name).first()
    
    def get_or_create(self, tag_name: str) -> Tag:
        """Get tag by name or create if it doesn't exist."""
        tag = self.get_by_name(tag_name)
        if not tag:
            tag = self.create(tag_name)
        return tag
    
    def get_all(self, limit: int = 100) -> List[Tag]:
        """Get all tags."""
        return self.db.query(Tag).order_by(Tag.tag_name).limit(limit).all()
    
    def get_popular_tags(self, limit: int = 20) -> List[Tag]:
        """Get most popular tags."""
        return self.db.query(
            Tag, func.count(BugTag.bug_id).label('bug_count')
        ).join(
            BugTag
        ).group_by(
            Tag.tag_id
        ).order_by(
            desc('bug_count')
        ).limit(limit).all()

