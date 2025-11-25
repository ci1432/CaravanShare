# src/services/payment_service.py
from ..models.payment import Payment
from ..models.reservation import Reservation, ReservationStatus
from ..repositories.payment_repository import PaymentRepository
from ..repositories.reservation_repository import ReservationRepository
from ..services.pricing_strategy import DiscountStrategy
from ..exceptions.base_exceptions import CaravanShareException

class PaymentService:
    """
    Service for handling payment creation and processing.
    """
    def __init__(
        self,
        payment_repo: PaymentRepository,
        reservation_repo: ReservationRepository
    ):
        self.payment_repo = payment_repo
        self.reservation_repo = reservation_repo

    def create_payment_for_reservation(
        self,
        reservation_id: str,
        strategy: DiscountStrategy
    ) -> Payment:
        """
        Creates a payment for an approved reservation using a given pricing strategy.
        """
        reservation = self.reservation_repo.get_by_id(reservation_id)
        if not reservation:
            raise CaravanShareException(f"Reservation with ID {reservation_id} not found.")

        if reservation.status != ReservationStatus.APPROVED:
            raise CaravanShareException("Payments can only be created for approved reservations.")

        # Calculate discount using the strategy pattern
        discount = strategy.calculate_discount(reservation.price, reservation.duration_days)
        final_amount = reservation.price - discount

        if final_amount < 0:
            final_amount = 0 # Price can't be negative

        # Create the payment object
        payment = Payment(reservation_id=reservation_id, amount=final_amount)

        # Save the payment
        self.payment_repo.add(payment)

        return payment
