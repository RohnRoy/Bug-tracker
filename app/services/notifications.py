"""
Service for sending notifications.
"""
from typing import List, Optional
from sqlalchemy.orm import Session

from app.db.models import Subscription, Bug, Tag, User
from app.repositories.bugs import BugRepository, UserRepository


class NotificationService:
    """Service for handling notifications."""
    
    def __init__(self, db: Session):
        self.db = db
        self.bug_repository = BugRepository(db)
        self.user_repository = UserRepository(db)
    
    def get_subscribers_for_bug(self, bug_id: int) -> List[User]:
        """Get users subscribed to a specific bug."""
        subscriptions = self.db.query(Subscription).filter(
            Subscription.bug_id == bug_id
        ).all()
        return [sub.user for sub in subscriptions]
    
    def get_subscribers_for_tag(self, tag_id: int) -> List[User]:
        """Get users subscribed to a specific tag."""
        subscriptions = self.db.query(Subscription).filter(
            Subscription.tag_id == tag_id
        ).all()
        return [sub.user for sub in subscriptions]
    
    def notify_duplicate_detected(self, bug_id: int, duplicate_bug_id: int):
        """
        Notify subscribers when a duplicate bug is detected.
        In a production system, this would send emails, push notifications, etc.
        """
        bug = self.bug_repository.get_by_id(bug_id)
        duplicate_bug = self.bug_repository.get_by_id(duplicate_bug_id)
        
        if not bug or not duplicate_bug:
            return
        
        # Get subscribers for the duplicate bug
        subscribers = self.get_subscribers_for_bug(duplicate_bug_id)
        
        # Filter subscribers who want duplicate notifications
        subscribers = [
            sub.user for sub in self.db.query(Subscription).filter(
                Subscription.bug_id == duplicate_bug_id,
                Subscription.notify_on_duplicate == True
            ).all()
        ]
        
        # In production, send notifications here
        # For now, we'll just log (or implement a simple notification system)
        for subscriber in subscribers:
            self._send_notification(
                subscriber,
                f"Duplicate bug detected: Bug #{bug_id} is similar to Bug #{duplicate_bug_id}",
                f"A new bug report (#{bug_id}) has been marked as a duplicate of Bug #{duplicate_bug_id}"
            )
    
    def notify_bug_updated(self, bug_id: int):
        """Notify subscribers when a bug is updated."""
        bug = self.bug_repository.get_by_id(bug_id)
        if not bug:
            return
        
        # Get subscribers
        subscribers = [
            sub.user for sub in self.db.query(Subscription).filter(
                Subscription.bug_id == bug_id,
                Subscription.notify_on_update == True
            ).all()
        ]
        
        # Also notify tag subscribers
        for bug_tag in bug.tags:
            tag_subscribers = self.get_subscribers_for_tag(bug_tag.tag_id)
            subscribers.extend(tag_subscribers)
        
        # Remove duplicates
        subscribers = list(set(subscribers))
        
        for subscriber in subscribers:
            self._send_notification(
                subscriber,
                f"Bug #{bug_id} has been updated",
                f"Bug '{bug.title}' has been updated"
            )
    
    def notify_similar_bug_submitted(self, bug_id: int, similar_bug_ids: List[int]):
        """
        Notify users when a similar bug is submitted.
        This helps users discover potential duplicates.
        """
        bug = self.bug_repository.get_by_id(bug_id)
        if not bug:
            return
        
        # Notify reporters of similar bugs
        for similar_bug_id in similar_bug_ids:
            similar_bug = self.bug_repository.get_by_id(similar_bug_id)
            if similar_bug and similar_bug.user_id != bug.user_id:
                user = self.user_repository.get_by_id(similar_bug.user_id)
                if user:
                    self._send_notification(
                        user,
                        f"Similar bug submitted: Bug #{bug_id}",
                        f"A new bug report (#{bug_id}) similar to your Bug #{similar_bug_id} has been submitted"
                    )
    
    def _send_notification(self, user: User, title: str, message: str):
        """
        Send a notification to a user.
        In production, this would integrate with email service, push notifications, etc.
        """
        # Placeholder for notification sending
        # Could integrate with:
        # - Email service (SendGrid, AWS SES)
        # - Push notifications
        # - WebSocket for real-time updates
        # - In-app notification system
        print(f"Notification to {user.username}: {title} - {message}")
        # In production: send_email(user.email, title, message) or send_push(user, title, message)

