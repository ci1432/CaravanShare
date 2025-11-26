# src/repositories/user_repository.py
from typing import Dict, List, Optional

from .base_repository import BaseRepository
from ..models.user import User

class UserRepository(BaseRepository[User]):
    """
    In-memory repository for managing users.
    """

    def __init__(self):
        self._users: Dict[str, User] = {}

    def add(self, user: User):
        """Adds a new user."""
        if user.user_id in self._users:
            raise ValueError("User with this ID already exists.")
        self._users[user.user_id] = user

    def get_by_id(self, user_id: str) -> Optional[User]:
        """Retrieves a user by ID."""
        return self._users.get(user_id)

    def get_by_contact(self, contact: str) -> Optional[User]:
        """Retrieves a user by their contact info."""
        for user in self._users.values():
            if user.contact == contact:
                return user
        return None

    def list_all(self) -> List[User]:
        """Retrieves all users."""
        return list(self._users.values())

    def update(self, user: User):
        """Updates an existing user."""
        if user.user_id not in self._users:
            raise ValueError("User with this ID does not exist.")
        self._users[user.user_id] = user
        
    def clear(self):
        """A helper method for testing to clear the repository."""
        self._users.clear()
