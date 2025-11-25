# tests/test_payment_service.py
import unittest
import sys
import os
from datetime import date

# Add the project root to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.models.user import User, UserRole
from src.models.caravan import Caravan
from src.models.reservation import Reservation
from src.repositories.user_repository import UserRepository
from src.repositories.caravan_repository import CaravanRepository
from src.repositories.reservation_repository import ReservationRepository
from src.repositories.payment_repository import PaymentRepository
from src.services.payment_service import PaymentService
from src.services.pricing_strategy import NoDiscountStrategy, LongStayDiscountStrategy
from src.exceptions.base_exceptions import CaravanShareException

class TestPaymentService(unittest.TestCase):
    """
    Unit tests for the PaymentService and Strategy Pattern for pricing.
    """

    def setUp(self):
        self.reservation_repo = ReservationRepository()
        self.payment_repo = PaymentRepository()
        self.payment_service = PaymentService(self.payment_repo, self.reservation_repo)

        # Test data
        self.guest = User("Guest", "guest@test.com", UserRole.GUEST, "pw")
        self.caravan = Caravan("host-id", "Van", 4, "Cali", 100.0)

        # Short reservation (3 days) - no discount expected
        self.short_reservation = Reservation(self.guest.user_id, self.caravan.caravan_id, date(2025, 1, 1), date(2025, 1, 4), 300.0)
        
        # Long reservation (10 days) - discount expected
        self.long_reservation = Reservation(self.guest.user_id, self.caravan.caravan_id, date(2025, 2, 1), date(2025, 2, 11), 1000.0)

    def test_payment_with_no_discount(self):
        """Tests payment creation with the no-discount strategy."""
        # Arrange
        self.short_reservation.approve() # Reservation must be approved
        self.reservation_repo.add(self.short_reservation)
        
        # Act
        payment = self.payment_service.create_payment_for_reservation(
            self.short_reservation.reservation_id,
            NoDiscountStrategy()
        )

        # Assert
        self.assertIsNotNone(payment)
        self.assertEqual(payment.amount, 300.0) # 3 days * 100 = 300

    def test_payment_with_long_stay_discount(self):
        """Tests payment creation with a 10% long-stay discount."""
        # Arrange
        self.long_reservation.approve()
        self.reservation_repo.add(self.long_reservation)
        
        # Act
        payment = self.payment_service.create_payment_for_reservation(
            self.long_reservation.reservation_id,
            LongStayDiscountStrategy(discount_rate=0.10, min_duration=7)
        )

        # Assert
        self.assertIsNotNone(payment)
        # 1000.0 (base) - 100.0 (10% discount) = 900.0
        self.assertEqual(payment.amount, 900.0)

    def test_payment_fails_for_pending_reservation(self):
        """Tests that payment cannot be created for a non-approved reservation."""
        # Arrange: Reservation is PENDING by default
        self.reservation_repo.add(self.short_reservation)

        # Act & Assert
        with self.assertRaisesRegex(CaravanShareException, "Payments can only be created for approved reservations."):
            self.payment_service.create_payment_for_reservation(
                self.short_reservation.reservation_id,
                NoDiscountStrategy()
            )

if __name__ == '__main__':
    unittest.main()
