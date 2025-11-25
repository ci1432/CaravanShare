# api_server.py
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

# Add the project root to the Python path
import sys
sys.path.insert(0, '.')

from src.repositories.caravan_repository import CaravanRepository
from src.repositories.user_repository import UserRepository
from src.models.caravan import Caravan
from src.models.user import User, UserRole

# --- Mock Data Setup ---
# In a real app, this would be a database connection.
# For now, we pre-populate our in-memory repositories with some data.
user_repo = UserRepository()
caravan_repo = CaravanRepository()

host_user = User("Api Host", "host@api.com", UserRole.HOST, "pw")
user_repo.add(host_user)

caravan1 = Caravan(host_user.user_id, "Python Cruiser", 4, "San Jose", 150.0)
caravan2 = Caravan(host_user.user_id, "Server Side Van", 2, "Palo Alto", 99.0)
caravan_repo.add(caravan1)
caravan_repo.add(caravan2)
# --- End Mock Data Setup ---


class ApiHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/api/caravans':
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

def run_server(server_class=HTTPServer, handler_class=ApiHandler, port=8000):
    server_address = ('', port)
    httpd = server_class(server_address, handler_class)
    print(f"Starting Python API server on http://localhost:{port}")
    httpd.serve_forever()

if __name__ == "__main__":
    run_server()
