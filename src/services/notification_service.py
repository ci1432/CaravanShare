# src/services/notification_service.py
from .observer import Observer
from ..models.reservation import Reservation

class NotificationService(Observer):
    """
    A concrete observer that simulates sending notifications upon certain events.
    """
    def update(self, notifier, event: str, data: any):
        """
        Receives an update from a subject and acts on it.
        """
        if event == "RESERVATION_CREATED":
            if isinstance(data, Reservation):
                self._send_host_notification_for_new_reservation(data)
        
        elif event == "RESERVATION_APPROVED":
            if isinstance(data, Reservation):
                self._send_guest_notification_for_approval(data)

    def _send_host_notification_for_new_reservation(self, reservation: Reservation):
        """Simulates sending a notification to the host."""
        print(
            f"[Notification] Host of caravan {reservation.caravan_id}, "
            f"you have a new reservation request (ID: {reservation.reservation_id}) "
            f"from guest {reservation.guest_id}."
        )

    def _send_guest_notification_for_approval(self, reservation: Reservation):
        """Simulates sending a notification to the guest."""
        print(
            f"[Notification] Guest {reservation.guest_id}, "
            f"your reservation (ID: {reservation.reservation_id}) has been approved!"
        )
