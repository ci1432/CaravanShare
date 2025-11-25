# tests/test_observer_pattern.py
import unittest
from unittest.mock import Mock
import sys
import os
from datetime import date

# Add the project root to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.models.user import User, UserRole
from src.models.caravan import Caravan
from src.repositories.user_repository import UserRepository
from src.repositories.caravan_repository import CaravanRepository
from src.repositories.reservation_repository import ReservationRepository
from src.services.reservation_service import ReservationService
from src.services.notification_service import NotificationService

class TestObserverPattern(unittest.TestCase):
    """
    Tests the implementation of the Observer pattern.
    """

    def setUp(self):
        """Set up the necessary components for the test."""
        self.user_repo = UserRepository()
        self.caravan_repo = CaravanRepository()
        self.reservation_repo = ReservationRepository()

        self.reservation_service = ReservationService(
            self.user_repo, self.caravan_repo, self.reservation_repo
        )

        # Create and add users and a caravan
        self.guest = User("Guest", "guest@test.com", UserRole.GUEST, "pw")
        self.host = User("Host", "host@test.com", UserRole.HOST, "pw")
        self.caravan = Caravan(self.host.user_id, "Test Van", 4, "Cali", 100)
        self.user_repo.add(self.guest)
        self.user_repo.add(self.host)
        self.caravan_repo.add(self.caravan)

    def test_notification_service_is_notified(self):
        """
        Tests that a registered observer (NotificationService) is notified
        when events occur in the ReservationService.
        """
        # Create a mock observer
        mock_notification_service = Mock(spec=NotificationService)

        # Register the mock observer
        self.reservation_service.register_observer(mock_notification_service)

        # --- Trigger the first event: create_reservation ---
        start_date = date(2025, 8, 1)
        end_date = date(2025, 8, 5)
        reservation = self.reservation_service.create_reservation(
            self.guest.user_id, self.caravan.caravan_id, start_date, end_date
        )

        # Assert that the observer's update method was called once
        mock_notification_service.update.assert_called_once()
        
        # Check the arguments it was called with
        call_args = mock_notification_service.update.call_args
        self.assertEqual(call_args[0][0], self.reservation_service) # subject
        self.assertEqual(call_args[0][1], "RESERVATION_CREATED")    # event
        self.assertEqual(call_args[0][2], reservation)              # data

        # --- Trigger the second event: approve_reservation ---
        self.reservation_service.approve_reservation(
            self.host.user_id, reservation.reservation_id
        )

        # Assert that the update method has now been called a total of two times
        self.assertEqual(mock_notification_service.update.call_count, 2)

        # Check the arguments of the second call
        call_args = mock_notification_service.update.call_args
        self.assertEqual(call_args[0][0], self.reservation_service) # subject
        self.assertEqual(call_args[0][1], "RESERVATION_APPROVED")   # event
        self.assertEqual(call_args[0][2], reservation)             # data


if __name__ == '__main__':
    unittest.main()
