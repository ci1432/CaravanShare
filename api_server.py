print("API Server v2.0 starting...")
# api_server.py
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from datetime import datetime

# Add the project root to the Python path
import sys
sys.path.insert(0, '.')

from src.repositories.caravan_repository import CaravanRepository
from src.repositories.user_repository import UserRepository
from src.repositories.reservation_repository import ReservationRepository
from src.services.reservation_service import ReservationService
from src.models.caravan import Caravan
from src.models.user import User, UserRole

# --- Mock Data Setup ---
# In a real app, this would be a database connection.
# For now, we pre-populate our in-memory repositories with some data.
user_repo = UserRepository()
caravan_repo = CaravanRepository()
reservation_repo = ReservationRepository()

# Create a guest user for making reservations
guest_user = User("Api Guest", "guest@api.com", UserRole.GUEST, "password123")
user_repo.add(guest_user)
print(f"Guest User ID for testing: {guest_user.user_id}") # Print guest user ID

host_user = User("Api Host", "host@api.com", UserRole.HOST, "pw")
user_repo.add(host_user)

caravan1 = Caravan(host_user.user_id, "Python Cruiser", 4, "San Jose", 150.0)
caravan2 = Caravan(host_user.user_id, "Server Side Van", 2, "Palo Alto", 99.0)
caravan_repo.add(caravan1)
caravan_repo.add(caravan2)

# --- Service Initialization ---
reservation_service = ReservationService(user_repo, caravan_repo, reservation_repo)
# --- End Mock Data Setup ---


class ApiHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith('/api/users/') and self.path.endswith('/reservations'):
            try:
                user_id = self.path.split('/')[-2]
                user = user_repo.get_by_id(user_id)
                if not user:
                    self.send_response(404)
                    self.send_header('Content-type', 'application/json')
                    self.send_header('Access-Control-Allow-Origin', '*')
                    self.end_headers()
                    self.wfile.write(json.dumps({"error": "User not found"}).encode('utf-8'))
                    return

                reservations = reservation_repo.get_by_user_id(user_id)
                reservations_dict = [
                    {
                        "id": r.reservation_id,
                        "caravan_id": r.caravan_id,
                        "start_date": r.start_date.isoformat(),
                        "end_date": r.end_date.isoformat(),
                        "price": r.price,
                        "status": r.status.value
                    }
                    for r in reservations
                ]
                
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps(reservations_dict).encode('utf-8'))

            except Exception as e:
                self.send_response(500)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps({"error": str(e)}).encode('utf-8'))

        elif self.path.startswith('/api/caravans/'):
            try:
                caravan_id = self.path.split('/')[-1]
                caravan = caravan_repo.get_by_id(caravan_id)
                if caravan:
                    self.send_response(200)
                    self.send_header('Content-type', 'application/json')
                    self.send_header('Access-Control-Allow-Origin', '*')
                    self.end_headers()
                    
                    caravan_dict = {
                        "id": caravan.caravan_id,
                        "name": caravan.name,
                        "location": caravan.location,
                        "price": caravan.daily_rate,
                        "rating": caravan.average_rating
                    }
                    self.wfile.write(json.dumps(caravan_dict).encode('utf-8'))
                else:
                    self.send_response(404)
                    self.send_header('Content-type', 'application/json')
                    self.send_header('Access-Control-Allow-Origin', '*')
                    self.end_headers()
                    self.wfile.write(json.dumps({"error": "Caravan not found"}).encode('utf-8'))
            except Exception as e:
                self.send_response(500)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"error": str(e)}).encode('utf-8'))

        elif self.path == '/api/caravans':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*') # Allow frontend to connect
            self.end_headers()

            caravans = caravan_repo.list_all()
            
            # Convert objects to dictionaries for JSON serialization
            caravans_dict = [
                {
                    "id": c.caravan_id,
                    "name": c.name,
                    "location": c.location,
                    "price": c.daily_rate,
                    "rating": c.average_rating
                }
                for c in caravans
            ]
            
            self.wfile.write(json.dumps(caravans_dict).encode('utf-8'))
        else:
            self.send_response(404)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({"error": "Not Found"}).encode('utf-8'))

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

    def do_POST(self):
        if self.path == '/api/login':
            try:
                content_length = int(self.headers['Content-Length'])
                post_data = self.rfile.read(content_length)
                data = json.loads(post_data)

                user = user_repo.get_by_contact(data['contact'])

                if user and user.verify_password(data['password']):
                    self.send_response(200)
                    self.send_header('Content-type', 'application/json')
                    self.send_header('Access-Control-Allow-Origin', '*')
                    self.end_headers()
                    self.wfile.write(json.dumps({"message": "Login successful", "user_id": user.user_id}).encode('utf-8'))
                else:
                    self.send_response(401)
                    self.send_header('Content-type', 'application/json')
                    self.send_header('Access-Control-Allow-Origin', '*')
                    self.end_headers()
                    self.wfile.write(json.dumps({"error": "Invalid credentials"}).encode('utf-8'))

            except Exception as e:
                self.send_response(500)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps({"error": str(e)}).encode('utf-8'))

        elif self.path == '/api/reservations':
            try:
                content_length = int(self.headers['Content-Length'])
                post_data = self.rfile.read(content_length)
                data = json.loads(post_data)

                if not all(k in data for k in ['user_id', 'caravan_id', 'start_date', 'end_date']):
                    self.send_response(400)
                    self.send_header('Content-type', 'application/json')
                    self.send_header('Access-Control-Allow-Origin', '*')
                    self.end_headers()
                    self.wfile.write(json.dumps({"error": "Missing required fields"}).encode('utf-8'))
                    return

                start_date = datetime.strptime(data['start_date'], '%Y-%m-%d').date()
                end_date = datetime.strptime(data['end_date'], '%Y-%m-%d').date()

                new_reservation = reservation_service.create_reservation(
                    guest_id=data['user_id'],
                    caravan_id=data['caravan_id'],
                    start_date=start_date,
                    end_date=end_date
                )

                self.send_response(201)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                
                # Convert reservation to a dictionary for the response
                reservation_dict = {
                    "id": new_reservation.reservation_id,
                    "caravan_id": new_reservation.caravan_id,
                    "guest_id": new_reservation.guest_id,
                    "start_date": new_reservation.start_date.isoformat(),
                    "end_date": new_reservation.end_date.isoformat(),
                    "price": new_reservation.price,
                    "status": new_reservation.status.value
                }
                self.wfile.write(json.dumps(reservation_dict).encode('utf-8'))

            except Exception as e:
                self.send_response(500)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps({"error": str(e)}).encode('utf-8'))

        elif self.path == '/api/users':
            try:
                content_length = int(self.headers['Content-Length'])
                post_data = self.rfile.read(content_length)
                data = json.loads(post_data)

                # Basic validation
                if not all(k in data for k in ['name', 'contact', 'role', 'password']):
                    self.send_response(400)
                    self.send_header('Content-type', 'application/json')
                    self.send_header('Access-Control-Allow-Origin', '*')
                    self.end_headers()
                    self.wfile.write(json.dumps({"error": "Missing required fields"}).encode('utf-8'))
                    return

                # Convert role string to UserRole enum
                role = UserRole[data['role'].upper()]
                
                new_user = User(
                    name=data['name'],
                    contact=data['contact'],
                    role=role,
                    password=data['password']
                )
                user_repo.add(new_user)

                self.send_response(201)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps({"id": new_user.user_id, "message": "User created"}).encode('utf-8'))

            except json.JSONDecodeError:
                self.send_response(400)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps({"error": "Invalid JSON"}).encode('utf-8'))
            except Exception as e:
                self.send_response(500)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps({"error": str(e)}).encode('utf-8'))
        else:
            self.send_response(404)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps({"error": "Not Found"}).encode('utf-8'))

def run_server(server_class=HTTPServer, handler_class=ApiHandler, port=8001):
    server_address = ('', port)
    httpd = server_class(server_address, handler_class)
    print(f"Starting Python API server on http://localhost:{port}")
    httpd.serve_forever()

if __name__ == "__main__":
    run_server(port=8001)
