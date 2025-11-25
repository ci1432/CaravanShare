# src/exceptions/auth_exceptions.py
from .base_exceptions import CaravanShareException

class AuthorizationError(CaravanShareException):
    """Raised when a user is not authorized to perform an action."""
    def __init__(self, message="You are not authorized to perform this action."):
        super().__init__(message)
