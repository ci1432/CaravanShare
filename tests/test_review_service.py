# tests/test_review_service.py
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
from src.repositories.review_repository import ReviewRepository
from src.services.review_service import ReviewService
from src.exceptions.base_exceptions import CaravanShareException
from src.exceptions.auth_exceptions import AuthorizationError

class TestReviewService(unittest.TestCase):
    """Unit tests for the ReviewService."""

    def setUp(self):
        self.user_repo = UserRepository()
        self.caravan_repo = CaravanRepository()
        self.reservation_repo = ReservationRepository()
        self.review_repo = ReviewRepository()
        
        self.review_service = ReviewService(
            self.review_repo, self.reservation_repo, self.user_repo, self.caravan_repo
        )

        # Test data
        self.host = User("Host", "host@test.com", UserRole.HOST, "pw")
        self.guest = User("Guest", "guest@test.com", UserRole.GUEST, "pw")
        self.other_user = User("Other", "other@test.com", UserRole.GUEST, "pw")
        self.caravan = Caravan(self.host.user_id, "Van", 4, "Cali", 100.0)
        
        self.user_repo.add(self.host)
        self.user_repo.add(self.guest)
        self.user_repo.add(self.other_user)
        self.caravan_repo.add(self.caravan)

        self.reservation = Reservation(self.guest.user_id, self.caravan.caravan_id, date(2025, 1, 1), date(2025, 1, 4), 300.0)
        self.reservation_repo.add(self.reservation)

    def test_leave_review_success(self):
        """Tests that a guest can successfully leave a review for a completed reservation."""
        # Arrange
        self.reservation.approve()
        self.reservation.complete() # Mark reservation as completed
        self.assertEqual(self.host.average_rating, 0)
        self.assertEqual(self.caravan.average_rating, 0)

        # Act
        review = self.review_service.leave_review(
            requester_id=self.guest.user_id,
            reservation_id=self.reservation.reservation_id,
            rating=5,
            comment="Great trip!"
        )

        # Assert
        self.assertIsNotNone(review)
        self.assertEqual(review.rating, 5)
        
        # Check that the review was saved
        saved_review = self.review_repo.get_by_id(review.review_id)
        self.assertEqual(saved_review, review)

        # Check that ratings were updated
        updated_host = self.user_repo.get_by_id(self.host.user_id)
        updated_caravan = self.caravan_repo.get_by_id(self.caravan.caravan_id)
        self.assertEqual(updated_host.average_rating, 5.0)
        self.assertEqual(updated_caravan.average_rating, 5.0)

    def test_leave_review_fails_for_incomplete_reservation(self):
        """Tests that a review cannot be left for a reservation that is not completed."""
        # Arrange: Reservation is PENDING by default
        
        # Act & Assert
        with self.assertRaisesRegex(CaravanShareException, "Reviews can only be left for completed reservations."):
            self.review_service.leave_review(
                requester_id=self.guest.user_id,
                reservation_id=self.reservation.reservation_id,
                rating=5,
                comment="Great trip!"
            )

    def test_leave_review_fails_for_wrong_user(self):
        """Tests that only the guest who made the reservation can leave a review."""
        # Arrange
        self.reservation.approve()
        self.reservation.complete()

        # Act & Assert
        with self.assertRaises(AuthorizationError):
            self.review_service.leave_review(
                requester_id=self.other_user.user_id, # A different user tries to leave the review
                reservation_id=self.reservation.reservation_id,
                rating=5,
                comment="I wasn't there but it looked fun."
            )

if __name__ == '__main__':
    unittest.main()
