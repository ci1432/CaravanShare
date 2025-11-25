# src/repositories/caravan_repository.py
from typing import Dict, List, Optional

from .base_repository import BaseRepository
from ..models.caravan import Caravan

class CaravanRepository(BaseRepository[Caravan]):
    """
    In-memory repository for managing caravans.
    """

    def __init__(self):
        self._caravans: Dict[str, Caravan] = {}

    def add(self, caravan: Caravan):
        """Adds a new caravan."""
        if caravan.caravan_id in self._caravans:
            raise ValueError("Caravan with this ID already exists.")
        self._caravans[caravan.caravan_id] = caravan

    def get_by_id(self, caravan_id: str) -> Optional[Caravan]:
        """Retrieves a caravan by ID."""
        return self._caravans.get(caravan_id)

    def list_all(self) -> List[Caravan]:
        """Retrieves all caravans."""
        return list(self._caravans.values())

    def update(self, caravan: Caravan):
        """Updates an existing caravan."""
        if caravan.caravan_id not in self._caravans:
            raise ValueError("Caravan with this ID does not exist.")
        self._caravans[caravan.caravan_id] = caravan

    def clear(self):
        """A helper method for testing to clear the repository."""
        self._caravans.clear()
