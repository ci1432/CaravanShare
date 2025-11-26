print("User Model v2.0 loaded...")
print("User Model v2.0 loaded...")
# src/models/user.py
import uuid
from enum import Enum

class UserRole(Enum):
    GUEST = "guest"
    HOST = "host"

class User:
    """
    Represents a user in the CaravanShare system.
    A user can be a Guest or a Host.
    """
    def __init__(self, name: str, contact: str, role: UserRole, password: str):
        if not name or not contact:
            raise ValueError("Name and contact cannot be empty.")
        
        self.user_id = str(uuid.uuid4())
        self.name = name
        self.contact = contact
        self.role = role
        self.password_hash = self._hash_password(password)
        self.verified = False
        self.reviews = []
        self.average_rating = 0.0

    def _hash_password(self, password: str) -> str:
        """
        Hashes the password. In a real application, use a strong hashing library
        like bcrypt.
        """
        # For demonstration purposes, using a simple placeholder.
        # Replace with a real hashing implementation.
        return f"hashed_{password}"

    def verify_password(self, password: str) -> bool:
        """Verifies the provided password against the stored hash."""
        return self.password_hash == self._hash_password(password)

    def update_profile(self, name: str = None, contact: str = None):
        """Updates the user's profile information."""
        if name:
            self.name = name
        if contact:
            self.contact = contact
            
    def add_review(self, review):
        """Adds a review and updates the average rating."""
        self.reviews.append(review)
        self.update_average_rating()

    def update_average_rating(self):
        """Calculates and updates the user's average rating."""
        if not self.reviews:
            self.average_rating = 0.0
        else:
            total_rating = sum(review.rating for review in self.reviews)
            self.average_rating = total_rating / len(self.reviews)

    def __repr__(self):
        return f"User(id={self.user_id}, name='{self.name}', role={self.role.name})"
