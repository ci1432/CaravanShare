# src/services/pricing_strategy.py
from abc import ABC, abstractmethod

class DiscountStrategy(ABC):
    """
    The interface for different discount calculation strategies.
    """
    @abstractmethod
    def calculate_discount(self, base_price: float, duration_days: int) -> float:
        """
        Calculates the discount amount.

        Args:
            base_price: The original price of the reservation.
            duration_days: The number of days for the reservation.

        Returns:
            The amount to be discounted.
        """
        pass

class NoDiscountStrategy(DiscountStrategy):
    """A strategy for when no discount is applied."""
    def calculate_discount(self, base_price: float, duration_days: int) -> float:
        return 0.0

class LongStayDiscountStrategy(DiscountStrategy):
    """
    A strategy that applies a 10% discount for stays of 7 days or longer.
    """
    def __init__(self, discount_rate: float = 0.10, min_duration: int = 7):
        self.discount_rate = discount_rate
        self.min_duration = min_duration

    def calculate_discount(self, base_price: float, duration_days: int) -> float:
        if duration_days >= self.min_duration:
            return base_price * self.discount_rate
        return 0.0
