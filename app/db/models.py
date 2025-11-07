"""
Database models for the Bug Knowledge System.
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum

from app.db.database import Base


class BugStatus(str, enum.Enum):
    """Bug status enumeration."""
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"
    DUPLICATE = "duplicate"


class UserRole(str, enum.Enum):
    """User role enumeration."""
    ADMIN = "admin"
    USER = "user"


class User(Base):
    """User model."""
    __tablename__ = "users"
    
    user_id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(100), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    role = Column(SQLEnum(UserRole), default=UserRole.USER, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    bugs = relationship("Bug", back_populates="reporter", cascade="all, delete-orphan")
    subscriptions = relationship("Subscription", back_populates="user", cascade="all, delete-orphan")


class Bug(Base):
    """Bug model."""
    __tablename__ = "bugs"
    
    bug_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    title = Column(String(200), nullable=False, index=True)
    description = Column(Text, nullable=False)
    status = Column(SQLEnum(BugStatus), default=BugStatus.OPEN, nullable=False)
    severity = Column(String(20), nullable=True)  # low, medium, high, critical
    priority = Column(String(20), nullable=True)  # low, medium, high, urgent
    environment = Column(String(100), nullable=True)  # e.g., "Production", "Staging", "Development"
    steps_to_reproduce = Column(Text, nullable=True)
    expected_behavior = Column(Text, nullable=True)
    actual_behavior = Column(Text, nullable=True)
    external_id = Column(String(100), nullable=True)  # For integration with JIRA, GitHub, etc.
    duplicate_of = Column(Integer, ForeignKey("bugs.bug_id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    reporter = relationship("User", back_populates="bugs")
    tags = relationship("BugTag", back_populates="bug", cascade="all, delete-orphan")
    duplicate_bugs = relationship("Bug", remote_side=[bug_id], backref="original_bug")


class Tag(Base):
    """Tag model."""
    __tablename__ = "tags"
    
    tag_id = Column(Integer, primary_key=True, index=True)
    tag_name = Column(String(50), unique=True, index=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Relationships
    bugs = relationship("BugTag", back_populates="tag")


class BugTag(Base):
    """Bug-Tag association model."""
    __tablename__ = "bug_tags"
    
    bug_id = Column(Integer, ForeignKey("bugs.bug_id"), primary_key=True)
    tag_id = Column(Integer, ForeignKey("tags.tag_id"), primary_key=True)
    
    # Relationships
    bug = relationship("Bug", back_populates="tags")
    tag = relationship("Tag", back_populates="bugs")


class Subscription(Base):
    """Subscription model for notifications."""
    __tablename__ = "subscriptions"
    
    subscription_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    bug_id = Column(Integer, ForeignKey("bugs.bug_id"), nullable=True)  # None for tag subscriptions
    tag_id = Column(Integer, ForeignKey("tags.tag_id"), nullable=True)  # None for bug subscriptions
    notify_on_update = Column(Boolean, default=True, nullable=False)
    notify_on_duplicate = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="subscriptions")
    bug = relationship("Bug")
    tag = relationship("Tag")

