# src/repositories/review_repository.py
from typing import Dict, List, Optional

from .base_repository import BaseRepository
from ..models.review import Review

class ReviewRepository(BaseRepository[Review]):
    """
    In-memory repository for managing reviews.
    """

    def __init__(self):
        self._reviews: Dict[str, Review] = {}

    def add(self, review: Review):
        """Adds a new review."""
        if review.review_id in self._reviews:
            raise ValueError("Review with this ID already exists.")
        self._reviews[review.review_id] = review

    def get_by_id(self, review_id: str) -> Optional[Review]:
        """Retrieves a review by ID."""
        return self._reviews.get(review_id)

    def list_all(self) -> List[Review]:
        """Retrieves all reviews."""
        return list(self._reviews.values())

    def clear(self):
        """A helper method for testing to clear the repository."""
        self._reviews.clear()
