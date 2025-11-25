# src/models/payment.py
import uuid
from enum import Enum
from datetime import datetime

class PaymentStatus(Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    REFUNDED = "refunded"

class Payment:
    """
    Represents a payment for a reservation.
    """
    def __init__(self, reservation_id: str, amount: float):
        if amount <= 0:
            raise ValueError("Payment amount must be positive.")
            
        self.payment_id = str(uuid.uuid4())
        self.reservation_id = reservation_id
        self.amount = amount
        self.status = PaymentStatus.PENDING
        self.created_at = datetime.utcnow()
        self.updated_at = self.created_at

    def complete(self):
        """Marks the payment as completed."""
        self.status = PaymentStatus.COMPLETED
        self.updated_at = datetime.utcnow()

    def fail(self):
        """Marks the payment as failed."""
        self.status = PaymentStatus.FAILED
        self.updated_at = datetime.utcnow()

    def refund(self):
        """Marks the payment as refunded."""
        if self.status != PaymentStatus.COMPLETED:
            raise ValueError("Only completed payments can be refunded.")
        self.status = PaymentStatus.REFUNDED
        self.updated_at = datetime.utcnow()

    def __repr__(self):
        return f"Payment(id={self.payment_id}, amount={self.amount}, status={self.status.name})"
