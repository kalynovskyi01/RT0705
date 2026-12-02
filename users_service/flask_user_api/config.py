
import os
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()


class Config:
    # Flask
    SECRET_KEY = os.getenv("SECRET_KEY", "une_cle_secrete_par_defaut")

    # MongoDB
    MONGO_URI = os.getenv("MONGO_URI")
    MONGO_DATABASE = os.getenv("MONGO_DATABASE")

    # Internal communication with Flask Web
    USERS_API_SECRET = os.getenv("USERS_API_SECRET")

    # Flask API
    DEBUG = os.getenv("FLASK_DEBUG", "false").lower() == "true"

client = MongoClient(
    Config.MONGO_URI,
    serverSelectionTimeoutMS=5000
)

db = client[Config.MONGO_DATABASE]

users_collection = db["users"]

# Unicité des comptes : empêche deux utilisateurs avec le même email ou username
users_collection.create_index("email", unique=True)
users_collection.create_index("username", unique=True)