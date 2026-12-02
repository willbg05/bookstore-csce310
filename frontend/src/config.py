import os

FLASK_API_URL = os.getenv("FLASK_API_URL", "http://127.0.0.1:5000").rstrip("/")
AUTH_SERVICE_URL = os.getenv("AUTH_URL", "http://127.0.0.1:8081").rstrip("/")