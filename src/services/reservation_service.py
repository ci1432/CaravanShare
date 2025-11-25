# src/services/reservation_service.py
from datetime import date

from ..models.user import User
from ..models.caravan import Caravan
from ..models.reservation import Reservation, ReservationStatus
from ..repositories.user_repository import UserRepository
from ..repositories.caravan_repository import CaravanRepository
from ..repositories.reservation_repository import ReservationRepository
from ..services.reservation_validator import ReservationValidator
from ..services.observer import Subject
from ..exceptions.base_exceptions import CaravanShareException
from ..exceptions.auth_exceptions import AuthorizationError

class ReservationFactory:
    """
    Factory for creating Reservation objects.
    This encapsulates the creation logic.
    """
    @staticmethod
    def create(guest: User, caravan: Caravan, start_date: date, end_date: date) -> Reservation:
        """
        Creates a new Reservation instance after calculating the price.
        """
        if not guest or not caravan:
            raise ValueError("Guest and Caravan must be provided.")
        
        duration = (end_date - start_date).days
        if duration <= 0:
            raise ValueError("Reservation must be for at least one day.")
            
        price = duration * caravan.daily_rate
        
        return Reservation(
            guest_id=guest.user_id,
            caravan_id=caravan.caravan_id,
            start_date=start_date,
            end_date=end_date,
            price=price
        )

class ReservationService:
    """
    Service that orchestrates the reservation process.
    It uses dependency injection for repositories and acts as a subject for notifications.
    """
    def __init__(
        self,
        user_repo: UserRepository,
        caravan_repo: CaravanRepository,
        reservation_repo: ReservationRepository
    ):
        self.user_repo = user_repo
        self.caravan_repo = caravan_repo
        self.reservation_repo = reservation_repo
        self._subject = Subject()

    def register_observer(self, observer):
        self._subject.register(observer)

    def unregister_observer(self, observer):
        self._subject.unregister(observer)

    def create_reservation(
        self,
        guest_id: str,
        caravan_id: str,
        start_date: date,
        end_date: date
    ) -> Reservation:
        """
        Creates and validates a new reservation, then notifies observers.
        """
        guest = self.user_repo.get_by_id(guest_id)
        if not guest:
            raise CaravanShareException(f"User with ID {guest_id} not found.")

        caravan = self.caravan_repo.get_by_id(caravan_id)
        if not caravan:
            raise CaravanShareException(f"Caravan with ID {caravan_id} not found.")

        existing_reservations = self.reservation_repo.get_by_caravan_id(caravan_id)

        validator = ReservationValidator(caravan, existing_reservations)
        validator.validate(start_date, end_date)

        new_reservation = ReservationFactory.create(guest, caravan, start_date, end_date)

        self.reservation_repo.add(new_reservation)

        # Notify observers about the new reservation
        self._subject.notify(self, "RESERVATION_CREATED", new_reservation)

        return new_reservation

    def approve_reservation(self, requester_id: str, reservation_id: str) -> Reservation:
        """
        Approves a pending reservation and notifies observers.
        """
        reservation = self._find_and_authorize(requester_id, reservation_id)
        reservation.approve()
        
        # Notify observers about the approval
        self._subject.notify(self, "RESERVATION_APPROVED", reservation)

        return reservation

    def reject_reservation(self, requester_id: str, reservation_id: str) -> Reservation:
        """
        Rejects a pending reservation. Only the caravan host can perform this action.
        """
        reservation = self._find_and_authorize(requester_id, reservation_id)
        reservation.reject()
        # Optionally, notify observers about rejection as well
        # self._subject.notify("RESERVATION_REJECTED", reservation)
        return reservation

    def complete_reservation(self, reservation_id: str) -> Reservation:
        """
        Marks an approved reservation as completed.
        This would typically be done after the rental period has ended.
        """
        reservation = self.reservation_repo.get_by_id(reservation_id)
        if not reservation:
            raise CaravanShareException(f"Reservation with ID {reservation_id} not found.")
        
        reservation.complete()
        # In a real app, you might notify observers here as well
        return reservation

    def _find_and_authorize(self, requester_id: str, reservation_id: str) -> Reservation:
        """
        Helper method to find a reservation and verify the requester is the host.
        """
        reservation = self.reservation_repo.get_by_id(reservation_id)
        if not reservation:
            raise CaravanShareException(f"Reservation with ID {reservation_id} not found.")

        caravan = self.caravan_repo.get_by_id(reservation.caravan_id)
        if not caravan:
            raise CaravanShareException(f"Associated caravan not found for reservation {reservation_id}.")

        if caravan.host_id != requester_id:
            raise AuthorizationError("Only the caravan host can modify the reservation.")

        return reservation