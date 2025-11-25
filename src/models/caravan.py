# src/models/caravan.py
import uuid
from enum import Enum
from typing import List, Optional

class CaravanStatus(Enum):
    AVAILABLE = "available"
    RESERVED = "reserved"
    MAINTENANCE = "maintenance"

class Caravan:
    """
    Represents a caravan available for rent.
    """
    def __init__(self, host_id: str, name: str, capacity: int, location: str, daily_rate: float):
        if not all([host_id, name, capacity > 0, location, daily_rate > 0]):
            raise ValueError("Invalid caravan data provided.")
            
        self.caravan_id = str(uuid.uuid4())
        self.host_id = host_id
        self.name = name
        self.capacity = capacity
        self.location = location
        self.daily_rate = daily_rate
        self.amenities: List[str] = []
        self.photos: List[str] = []
        self.status = CaravanStatus.AVAILABLE
        self.reviews = []
        self.average_rating = 0.0

    def update_details(self, name: str = None, capacity: int = None, daily_rate: float = None):
        """Updates the caravan's details."""
        if name:
            self.name = name
        if capacity and capacity > 0:
            self.capacity = capacity
        if daily_rate and daily_rate > 0:
            self.daily_rate = daily_rate

    def add_amenity(self, amenity: str):
        """Adds an amenity to the caravan."""
        if amenity not in self.amenities:
            self.amenities.append(amenity)

    def add_photo(self, photo_url: str):
        """Adds a photo URL to the caravan."""
        if photo_url not in self.photos:
            self.photos.append(photo_url)

    def change_status(self, new_status: CaravanStatus):
        """Changes the caravan's availability status."""
        self.status = new_status
        
    def add_review(self, review):
        """Adds a review and updates the average rating."""
        self.reviews.append(review)
        self.update_average_rating()

    def update_average_rating(self):
        """Calculates and updates the caravan's average rating."""
        if not self.reviews:
            self.average_rating = 0.0
        else:
            total_rating = sum(review.rating for review in self.reviews)
            self.average_rating = total_rating / len(self.reviews)

    def __repr__(self):
        return f"Caravan(id={self.caravan_id}, name='{self.name}', status={self.status.name})"
