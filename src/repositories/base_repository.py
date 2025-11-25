# src/repositories/base_repository.py
from abc import ABC, abstractmethod
from typing import TypeVar, Generic, List, Optional

T = TypeVar('T')

class BaseRepository(Generic[T], ABC):
    """
    Abstract base class for repositories.
    """

    @abstractmethod
    def add(self, entity: T):
        """Adds a new entity to the repository."""
        pass

    @abstractmethod
    def get_by_id(self, entity_id: str) -> Optional[T]:
        """Retrieves an entity by its ID."""
        pass

    @abstractmethod
    def list_all(self) -> List[T]:
        """Retrieves all entities."""
        pass
