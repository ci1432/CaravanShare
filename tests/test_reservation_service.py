# tests/test_reservation_service.py
import unittest
import sys
import os
from datetime import date, timedelta

# Add the project root to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.models.user import User, UserRole
from src.models.caravan import Caravan, CaravanStatus
from src.models.reservation import ReservationStatus
from src.repositories.user_repository import UserRepository
from src.repositories.caravan_repository import CaravanRepository
from src.repositories.reservation_repository import ReservationRepository
from src.services.reservation_service import ReservationService
from src.exceptions.reservation_exceptions import OverlappingReservationError, CaravanNotAvailableError
from src.exceptions.base_exceptions import CaravanShareException
from src.exceptions.auth_exceptions import AuthorizationError

class TestReservationService(unittest.TestCase):
    """
    Unit tests for the ReservationService.
    """

    def setUp(self):
        """
        Set up fresh repositories and the service for each test.
        This ensures test isolation.
        """
        self.user_repo = UserRepository()
        self.caravan_repo = CaravanRepository()
        self.reservation_repo = ReservationRepository()

        self.service = ReservationService(
            user_repo=self.user_repo,
            caravan_repo=self.caravan_repo,
            reservation_repo=self.reservation_repo
        )

        # Create common test data
        self.guest = User(name="Test Guest", contact="guest@test.com", role=UserRole.GUEST, password="pw")
        self.host = User(name="Test Host", contact="host@test.com", role=UserRole.HOST, password="pw")
        self.another_user = User(name="Another User", contact="another@test.com", role=UserRole.GUEST, password="pw")
        self.caravan = Caravan(host_id=self.host.user_id, name="Test Caravan", capacity=4, location="Test Location", daily_rate=100.0)

        self.user_repo.add(self.guest)
        self.user_repo.add(self.host)
        self.user_repo.add(self.another_user)
        self.caravan_repo.add(self.caravan)

    def test_create_reservation_success(self):
        """
        Tests that a reservation can be created successfully.
        """
        start_date = date(2025, 1, 10)
        end_date = date(2025, 1, 15)

        reservation = self.service.create_reservation(
            guest_id=self.guest.user_id,
            caravan_id=self.caravan.caravan_id,
            start_date=start_date,
            end_date=end_date
        )

        self.assertIsNotNone(reservation)
        self.assertEqual(reservation.guest_id, self.guest.user_id)
        self.assertEqual(reservation.caravan_id, self.caravan.caravan_id)
        self.assertEqual(reservation.price, 500.0) # 5 days * 100.0
        self.assertEqual(reservation.status, ReservationStatus.PENDING)

        # Check that it was saved
        saved_reservation = self.reservation_repo.get_by_id(reservation.reservation_id)
        self.assertEqual(saved_reservation, reservation)

    def test_create_reservation_fails_on_overlap(self):
        """
        Tests that creating a reservation fails if the dates overlap.
        """
        # Arrange: Create an existing reservation
        existing_start = date(2025, 2, 5)
        existing_end = date(2025, 2, 10)
        self.service.create_reservation(self.guest.user_id, self.caravan.caravan_id, existing_start, existing_end)

        # Act & Assert: Try to create an overlapping reservation
        overlapping_start = date(2025, 2, 8)
        overlapping_end = date(2025, 2, 12)
        
        with self.assertRaises(OverlappingReservationError):
            self.service.create_reservation(
                guest_id=self.guest.user_id,
                caravan_id=self.caravan.caravan_id,
                start_date=overlapping_start,
                end_date=overlapping_end
            )

    def test_create_reservation_fails_if_caravan_not_available(self):
        """
        Tests that creating a reservation fails if the caravan is not available.
        """
        # Arrange: Set caravan status to MAINTENANCE
        self.caravan.change_status(CaravanStatus.MAINTENANCE)

        # Act & Assert
        start_date = date(2025, 3, 1)
        end_date = date(2025, 3, 5)

        with self.assertRaises(CaravanNotAvailableError):
            self.service.create_reservation(
                guest_id=self.guest.user_id,
                caravan_id=self.caravan.caravan_id,
                start_date=start_date,
                end_date=end_date
            )

    def test_create_reservation_fails_for_nonexistent_user(self):
        """
        Tests that creating a reservation fails if the user does not exist.
        """
        with self.assertRaisesRegex(CaravanShareException, "User with ID .* not found"):
            self.service.create_reservation(
                guest_id="nonexistent-user-id",
                caravan_id=self.caravan.caravan_id,
                start_date=date(2025, 4, 1),
                end_date=date(2025, 4, 5)
            )

    def test_approve_reservation_success(self):
        """Tests that a host can approve a reservation."""
        reservation = self.service.create_reservation(self.guest.user_id, self.caravan.caravan_id, date(2025, 5, 1), date(2025, 5, 5))
        self.assertEqual(reservation.status, ReservationStatus.PENDING)

        self.service.approve_reservation(self.host.user_id, reservation.reservation_id)
        self.assertEqual(reservation.status, ReservationStatus.APPROVED)

    def test_approve_reservation_fails_for_non_host(self):
        """Tests that a non-host cannot approve a reservation."""
        reservation = self.service.create_reservation(self.guest.user_id, self.caravan.caravan_id, date(2025, 6, 1), date(2025, 6, 5))
        
        with self.assertRaises(AuthorizationError):
            self.service.approve_reservation(self.another_user.user_id, reservation.reservation_id)

    def test_reject_reservation_success(self):
        """Tests that a host can reject a reservation."""
        reservation = self.service.create_reservation(self.guest.user_id, self.caravan.caravan_id, date(2025, 7, 1), date(2025, 7, 5))
        self.assertEqual(reservation.status, ReservationStatus.PENDING)

        self.service.reject_reservation(self.host.user_id, reservation.reservation_id)
        self.assertEqual(reservation.status, ReservationStatus.REJECTED)

    def test_approve_fails_for_nonexistent_reservation(self):
        """Tests that approving a non-existent reservation fails."""
        with self.assertRaisesRegex(CaravanShareException, "Reservation with ID .* not found"):
            self.service.approve_reservation(self.host.user_id, "nonexistent-id")

if __name__ == '__main__':
    unittest.main()
