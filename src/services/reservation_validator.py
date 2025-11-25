# src/services/reservation_validator.py
from datetime import date
from typing import List

from ..models.caravan import Caravan, CaravanStatus
from ..models.reservation import Reservation, ReservationStatus
from ..exceptions.reservation_exceptions import (
    CaravanNotAvailableError,
    OverlappingReservationError,
)

class ReservationValidator:
    """
    Encapsulates the business rules for validating a new reservation.
    """

    def __init__(self, caravan: Caravan, existing_reservations: List[Reservation]):
        """
        Initializes the validator with the context needed for validation.

        Args:
            caravan: The caravan being reserved.
            existing_reservations: A list of existing reservations for that caravan.
        """
        self.caravan = caravan
        self.existing_reservations = existing_reservations

    def validate(self, start_date: date, end_date: date):
        """
        Runs all validation checks for a potential reservation.

        Args:
            start_date: The proposed start date of the reservation.
            end_date: The proposed end date of the reservation.

        Raises:
            CaravanNotAvailableError: If the caravan is not available.
            OverlappingReservationError: If the dates conflict with an existing reservation.
        """
        self._check_caravan_is_available()
        self._check_for_overlapping_reservations(start_date, end_date)

    def _check_caravan_is_available(self):
        """
        Validates that the caravan's status is AVAILABLE.
        """
        if self.caravan.status != CaravanStatus.AVAILABLE:
            raise CaravanNotAvailableError(
                f"Caravan {self.caravan.name} is currently in '{self.caravan.status.value}' status."
            )

    def _check_for_overlapping_reservations(self, start_date: date, end_date: date):
        """
        Validates that the proposed dates do not overlap with existing reservations.
        
        A new reservation (S_new, E_new) overlaps with an existing one (S_exist, E_exist) if:
        S_exist < E_new AND S_new < E_exist
        """
        for r in self.existing_reservations:
            # We only care about approved or pending reservations for checking conflicts
            if r.status not in [ReservationStatus.APPROVED, ReservationStatus.PENDING]:
                continue

            # The new reservation's start date is during an existing reservation
            if r.start_date <= start_date < r.end_date:
                raise OverlappingReservationError("Reservation start date conflicts with an existing booking.")
            
            # The new reservation's end date is during an existing reservation
            if r.start_date < end_date <= r.end_date:
                raise OverlappingReservationError("Reservation end date conflicts with an existing booking.")

            # The new reservation completely envelops an existing reservation
            if start_date <= r.start_date and end_date >= r.end_date:
                raise OverlappingReservationError("Reservation period completely envelops an existing booking.")
