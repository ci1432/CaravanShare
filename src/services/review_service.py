# src/services/review_service.py
from ..models.review import Review
from ..models.reservation import ReservationStatus
from ..repositories.review_repository import ReviewRepository
from ..repositories.reservation_repository import ReservationRepository
from ..repositories.user_repository import UserRepository
from ..repositories.caravan_repository import CaravanRepository
from ..exceptions.base_exceptions import CaravanShareException
from ..exceptions.auth_exceptions import AuthorizationError

class ReviewService:
    """
    Service for managing reviews.
    """
    def __init__(
        self,
        review_repo: ReviewRepository,
        reservation_repo: ReservationRepository,
        user_repo: UserRepository,
        caravan_repo: CaravanRepository
    ):
        self.review_repo = review_repo
        self.reservation_repo = reservation_repo
        self.user_repo = user_repo
        self.caravan_repo = caravan_repo

    def leave_review(
        self,
        requester_id: str,
        reservation_id: str,
        rating: int,
        comment: str
    ) -> Review:
        """
        Allows a guest to leave a review for a completed reservation.
        The review is applied to both the caravan and the host.
        """
        reservation = self.reservation_repo.get_by_id(reservation_id)
        if not reservation:
            raise CaravanShareException(f"Reservation with ID {reservation_id} not found.")

        # 1. Authorization: Only the guest of this reservation can leave a review.
        if reservation.guest_id != requester_id:
            raise AuthorizationError("Only the guest who made the reservation can leave a review.")

        # 2. Validation: Reviews can only be left for completed reservations.
        if reservation.status != ReservationStatus.COMPLETED:
            raise CaravanShareException("Reviews can only be left for completed reservations.")

        caravan = self.caravan_repo.get_by_id(reservation.caravan_id)
        if not caravan:
            raise CaravanShareException(f"Caravan for reservation {reservation_id} not found.")
            
        host = self.user_repo.get_by_id(caravan.host_id)
        if not host:
            raise CaravanShareException(f"Host for caravan {caravan.caravan_id} not found.")

        # 3. Create and save the review
        # The review's subject can be the caravan, but we'll also link it to the host.
        review = Review(
            author_id=requester_id,
            subject_id=caravan.caravan_id,
            rating=rating,
            comment=comment
        )
        self.review_repo.add(review)

        # 4. Update ratings for both caravan and host
        caravan.add_review(review)
        host.add_review(review)

        # 5. Persist the updated caravan and host objects
        self.caravan_repo.update(caravan)
        self.user_repo.update(host)

        return review
