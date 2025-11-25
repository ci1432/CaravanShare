# src/repositories/payment_repository.py
from typing import Dict, List, Optional

from .base_repository import BaseRepository
from ..models.payment import Payment

class PaymentRepository(BaseRepository[Payment]):
    """
    In-memory repository for managing payments.
    """

    def __init__(self):
        self._payments: Dict[str, Payment] = {}

    def add(self, payment: Payment):
        """Adds a new payment."""
        if payment.payment_id in self._payments:
            raise ValueError("Payment with this ID already exists.")
        self._payments[payment.payment_id] = payment

    def get_by_id(self, payment_id: str) -> Optional[Payment]:
        """Retrieves a payment by ID."""
        return self._payments.get(payment_id)

    def list_all(self) -> List[Payment]:
        """Retrieves all payments."""
        return list(self._payments.values())

    def clear(self):
        """A helper method for testing to clear the repository."""
        self._payments.clear()
