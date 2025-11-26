# src/repositories/reservation_repository.py
from typing import Dict, List, Optional
from collections import defaultdict

from .base_repository import BaseRepository
from ..models.reservation import Reservation

class ReservationRepository(BaseRepository[Reservation]):
    """
    In-memory repository for managing reservations.
    It uses dictionaries to provide efficient lookups.
    """

    def __init__(self):
        self._reservations: Dict[str, Reservation] = {}
        self._by_caravan: Dict[str, List[str]] = defaultdict(list)

    def add(self, reservation: Reservation):
        """
        Adds a new reservation to the repository.
        Provides O(1) insertion time.
        """
        if reservation.reservation_id in self._reservations:
            # In a real scenario, this should raise a specific exception
            raise ValueError("Reservation with this ID already exists.")
        
        self._reservations[reservation.reservation_id] = reservation
        self._by_caravan[reservation.caravan_id].append(reservation.reservation_id)

    def get_by_id(self, reservation_id: str) -> Optional[Reservation]:
        """
        Retrieves a reservation by its ID.
        Provides O(1) lookup time.
        """
        return self._reservations.get(reservation_id)

    def list_all(self) -> List[Reservation]:
        """
        Retrieves all reservations.
        """
        return list(self._reservations.values())

    def get_by_caravan_id(self, caravan_id: str) -> List[Reservation]:
        """
        Retrieves all reservations for a specific caravan.
        This is efficient as it uses the caravan_id index.
        """
        reservation_ids = self._by_caravan.get(caravan_id, [])
        return [self._reservations[res_id] for res_id in reservation_ids]

    def get_by_user_id(self, user_id: str) -> List[Reservation]:
        """
        Retrieves all reservations made by a specific user.
        """
        return [res for res in self._reservations.values() if res.guest_id == user_id]

    def clear(self):
        """A helper method for testing to clear the repository."""
        self._reservations.clear()
        self._by_caravan.clear()
