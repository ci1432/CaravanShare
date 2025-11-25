# main.py
import sys
from datetime import datetime

# Add the project root to the Python path
sys.path.insert(0, '.')

from src.models.user import User, UserRole
from src.models.caravan import Caravan
from src.repositories.user_repository import UserRepository
from src.repositories.caravan_repository import CaravanRepository
from src.repositories.reservation_repository import ReservationRepository
from src.repositories.review_repository import ReviewRepository
from src.repositories.payment_repository import PaymentRepository
from src.services.reservation_service import ReservationService
from src.services.review_service import ReviewService
from src.services.payment_service import PaymentService
from src.services.notification_service import NotificationService
from src.services.pricing_strategy import NoDiscountStrategy, LongStayDiscountStrategy
from src.exceptions.base_exceptions import CaravanShareException

class Application:
    """
    The main application class that wires everything together.
    """
    def __init__(self):
        # Setup repositories
        self.user_repo = UserRepository()
        self.caravan_repo = CaravanRepository()
        self.reservation_repo = ReservationRepository()
        self.review_repo = ReviewRepository()
        self.payment_repo = PaymentRepository()

        # Setup services
        self.reservation_service = ReservationService(self.user_repo, self.caravan_repo, self.reservation_repo)
        self.review_service = ReviewService(self.review_repo, self.reservation_repo, self.user_repo, self.caravan_repo)
        self.payment_service = PaymentService(self.payment_repo, self.reservation_repo)
        
        # Setup observer pattern
        notification_service = NotificationService()
        self.reservation_service.register_observer(notification_service)

        print("CaravanShare CLI Initialized.")

    def run(self):
        """Starts the main application loop."""
        self._print_help()
        while True:
            try:
                command_line = input("> ").strip()
                if not command_line:
                    continue
                
                parts = command_line.split()
                command = parts[0].lower()
                args = parts[1:]

                if command == "exit":
                    print("Exiting...")
                    break
                elif command == "help":
                    self._print_help()
                elif command == "register_user":
                    self._register_user(args)
                elif command == "add_caravan":
                    self._add_caravan(args)
                elif command == "create_reservation":
                    self._create_reservation(args)
                elif command == "approve_reservation":
                    self._approve_reservation(args)
                elif command == "complete_reservation":
                    self._complete_reservation(args)
                elif command == "leave_review":
                    self._leave_review(args)
                elif command == "show_users":
                    self._show_users()
                elif command == "show_caravans":
                    self._show_caravans()
                else:
                    print(f"Unknown command: {command}")

            except CaravanShareException as e:
                print(f"[ERROR] {e.message}")
            except (ValueError, IndexError) as e:
                print(f"[Invalid Input] {e}")
            except Exception as e:
                print(f"[An Unexpected Error Occurred] {e}")

    def _print_help(self):
        print("\n--- CaravanShare CLI Commands ---")
        print("  register_user <name> <contact> <role(host/guest)> <password>")
        print("  add_caravan <host_id> <name> <capacity> <location> <daily_rate>")
        print("  create_reservation <guest_id> <caravan_id> <YYYY-MM-DD_start> <YYYY-MM-DD_end>")
        print("  approve_reservation <host_id> <reservation_id>")
        print("  complete_reservation <reservation_id>")
        print("  leave_review <guest_id> <reservation_id> <rating(1-5)> <comment>")
        print("  show_users")
        print("  show_caravans")
        print("  help")
        print("  exit\n")

    def _register_user(self, args):
        name, contact, role_str, password = args
        role = UserRole(role_str.lower())
        user = User(name, contact, role, password)
        self.user_repo.add(user)
        print(f"User '{name}' registered with ID: {user.user_id}")

    def _add_caravan(self, args):
        host_id, name, capacity_str, location, daily_rate_str = args
        capacity = int(capacity_str)
        daily_rate = float(daily_rate_str)
        caravan = Caravan(host_id, name, capacity, location, daily_rate)
        self.caravan_repo.add(caravan)
        print(f"Caravan '{name}' added with ID: {caravan.caravan_id}")

    def _create_reservation(self, args):
        guest_id, caravan_id, start_str, end_str = args
        start_date = datetime.strptime(start_str, "%Y-%m-%d").date()
        end_date = datetime.strptime(end_str, "%Y-%m-%d").date()
        reservation = self.reservation_service.create_reservation(guest_id, caravan_id, start_date, end_date)
        print(f"Reservation created with ID: {reservation.reservation_id}")

    def _approve_reservation(self, args):
        host_id, reservation_id = args
        self.reservation_service.approve_reservation(host_id, reservation_id)
        print(f"Reservation {reservation_id} approved.")

    def _complete_reservation(self, args):
        reservation_id, = args
        self.reservation_service.complete_reservation(reservation_id)
        print(f"Reservation {reservation_id} marked as completed.")

    def _leave_review(self, args):
        guest_id, reservation_id, rating_str, comment = args
        rating = int(rating_str)
        self.review_service.leave_review(guest_id, reservation_id, rating, comment)
        print(f"Review left for reservation {reservation_id}.")

    def _show_users(self):
        users = self.user_repo.list_all()
        if not users:
            print("No users found.")
            return
        for user in users:
            print(f"- ID: {user.user_id}, Name: {user.name}, Role: {user.role.value}, Rating: {user.average_rating:.2f}")

    def _show_caravans(self):
        caravans = self.caravan_repo.list_all()
        if not caravans:
            print("No caravans found.")
            return
        for caravan in caravans:
            print(f"- ID: {caravan.caravan_id}, Name: {caravan.name}, Host: {caravan.host_id}, Rate: {caravan.daily_rate}, Rating: {caravan.average_rating:.2f}")


if __name__ == "__main__":
    app = Application()
    app.run()
