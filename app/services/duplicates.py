"""
Service for duplicate bug detection.
"""
from typing import List, Tuple
from difflib import SequenceMatcher
import re

from app.db.models import Bug
from app.repositories.bugs import BugRepository
from app.core.config import settings


class DuplicateDetectionService:
    """Service for detecting duplicate bugs."""
    
    def __init__(self, bug_repository: BugRepository):
        self.bug_repository = bug_repository
        self.similarity_threshold = settings.SIMILARITY_THRESHOLD
    
    def calculate_similarity(self, text1: str, text2: str) -> float:
        """Calculate similarity between two texts using SequenceMatcher."""
        # Normalize text: lowercase, remove extra whitespace
        text1 = self._normalize_text(text1)
        text2 = self._normalize_text(text2)
        
        if not text1 or not text2:
            return 0.0
        
        return SequenceMatcher(None, text1, text2).ratio()
    
    def _normalize_text(self, text: str) -> str:
        """Normalize text for comparison."""
        # Convert to lowercase
        text = text.lower()
        # Remove special characters, keep only alphanumeric and spaces
        text = re.sub(r'[^a-z0-9\s]', ' ', text)
        # Remove extra whitespace
        text = ' '.join(text.split())
        return text
    
    def check_duplicate(
        self,
        title: str,
        description: str,
        exclude_bug_id: int = None
    ) -> Tuple[bool, List[Tuple[Bug, float]]]:
        """
        Check if a bug is a duplicate.
        
        Returns:
            Tuple of (is_duplicate, list of (similar_bug, similarity_score))
        """
        # Get similar bugs based on title/description
        similar_bugs = self.bug_repository.get_similar_bugs(description, title, limit=20)
        
        # Filter out the bug being checked (if updating)
        if exclude_bug_id:
            similar_bugs = [b for b in similar_bugs if b.bug_id != exclude_bug_id]
        
        # Calculate similarity scores
        bug_scores = []
        for bug in similar_bugs:
            # Combine title and description for comparison
            combined_text = f"{title} {description}"
            bug_text = f"{bug.title} {bug.description}"
            
            similarity = self.calculate_similarity(combined_text, bug_text)
            
            # Also check title similarity (weighted higher)
            title_similarity = self.calculate_similarity(title, bug.title)
            
            # Weighted average: 40% title, 60% combined
            final_similarity = (title_similarity * 0.4) + (similarity * 0.6)
            
            if final_similarity >= self.similarity_threshold:
                bug_scores.append((bug, final_similarity))
        
        # Sort by similarity score (highest first)
        bug_scores.sort(key=lambda x: x[1], reverse=True)
        
        is_duplicate = len(bug_scores) > 0
        return is_duplicate, bug_scores
    
    def find_most_similar(self, bugs: List[Tuple[Bug, float]]) -> Tuple[Bug, float]:
        """Find the most similar bug from a list."""
        if not bugs:
            return None, 0.0
        return bugs[0]  # Already sorted by similarity

