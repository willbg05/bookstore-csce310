import os
from dotenv import load_dotenv


load_dotenv()

class Config:
    MONGO_URI = os.getenv("MONGO_URI")
    MONGO_DB_NAME = os.getenv("MONGO_DB_NAME")
    
    MYSQL_HOST = os.getenv("MYSQL_HOST", "127.0.0.1")
    MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
    
    FLASK_API_URL = os.getenv("FLASK_API_URL", "http://127.0.0.1:5000").rstrip("/")
    