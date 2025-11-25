# src/exceptions/base_exceptions.py

class CaravanShareException(Exception):
    """Base exception class for the CaravanShare application."""
    def __init__(self, message="An application error occurred."):
        self.message = message
        super().__init__(self.message)
