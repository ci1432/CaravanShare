# src/models/reservation.py
import uuid
from enum import Enum
from datetime import date, datetime

class ReservationStatus(Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    CANCELED = "canceled"
    COMPLETED = "completed"

class Reservation:
    """
    Represents a reservation of a caravan by a user.
    """
    def __init__(self, guest_id: str, caravan_id: str, start_date: date, end_date: date, price: float):
        if start_date >= end_date:
            raise ValueError("Start date must be before end date.")
        if price <= 0:
            raise ValueError("Price must be positive.")
            
        self.reservation_id = str(uuid.uuid4())
        self.guest_id = guest_id
        self.caravan_id = caravan_id
        self.start_date = start_date
        self.end_date = end_date
        self.price = price
        self.status = ReservationStatus.PENDING
        self.created_at = datetime.utcnow()

    def approve(self):
        """Approves the reservation. This action is typically done by the host."""
        if self.status != ReservationStatus.PENDING:
            raise ValueError("Only pending reservations can be approved.")
        self.status = ReservationStatus.APPROVED

    def reject(self):
        """Rejects the reservation. This action is typically done by the host."""
        if self.status != ReservationStatus.PENDING:
            raise ValueError("Only pending reservations can be rejected.")
        self.status = ReservationStatus.REJECTED

    def cancel(self):
        """Cancels the reservation. This can be done by the guest or host."""
        if self.status in [ReservationStatus.COMPLETED, ReservationStatus.CANCELED]:
            raise ValueError("Cannot cancel a completed or already canceled reservation.")
        self.status = ReservationStatus.CANCELED

    def complete(self):
        """Marks the reservation as completed after the rental period."""
        if self.status != ReservationStatus.APPROVED:
            raise ValueError("Only approved reservations can be completed.")
        self.status = ReservationStatus.COMPLETED

    @property
    def duration_days(self) -> int:
        """Calculates the duration of the reservation in days."""
        return (self.end_date - self.start_date).days

    def __repr__(self):
        return f"Reservation(id={self.reservation_id}, caravan={self.caravan_id}, status={self.status.name})"
