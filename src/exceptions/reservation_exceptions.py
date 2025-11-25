# src/exceptions/reservation_exceptions.py
from .base_exceptions import CaravanShareException

class InvalidReservationError(CaravanShareException):
    """Raised when a reservation has invalid data, like a negative duration."""
    def __init__(self, message="The reservation details are invalid."):
        super().__init__(message)

class OverlappingReservationError(CaravanShareException):
    """Raised when a reservation conflicts with an existing one."""
    def __init__(self, message="The selected dates are not available."):
        super().__init__(message)

class InsufficientFundsError(CaravanShareException):
    """Raised when the user cannot afford the reservation."""
    def __init__(self, message="Insufficient funds to make the reservation."):
        super().__init__(message)

class CaravanNotAvailableError(CaravanShareException):
    """Raised when the caravan is not in an available state."""
    def __init__(self, message="The caravan is not available for booking."):
        super().__init__(message)
