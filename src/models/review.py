# src/models/review.py
import uuid
from datetime import datetime

class Review:
    """
    Represents a review and rating for a user or a caravan.
    """
    def __init__(self, author_id: str, subject_id: str, rating: int, comment: str):
        if not (1 <= rating <= 5):
            raise ValueError("Rating must be between 1 and 5.")
        
        self.review_id = str(uuid.uuid4())
        self.author_id = author_id
        self.subject_id = subject_id # Can be a user_id or caravan_id
        self.rating = rating
        self.comment = comment
        self.created_at = datetime.utcnow()

    def __repr__(self):
        return f"Review(id={self.review_id}, rating={self.rating}, author={self.author_id})"
