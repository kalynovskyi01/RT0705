
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "une_cle_secrete_par_defaut")

    # TMDB
    TMDB_API_TOKEN = os.getenv("TMDB_API_KEY")
    TMDB_BASE_URL = "https://api.themoviedb.org/3"

    # MongoDB
    MONGO_URI = os.getenv("MONGO_URI")
    MONGO_DATABASE = os.getenv("MONGO_DATABASE")

    # Flask API
    DEBUG = os.getenv("FLASK_DEBUG", "false").lower() == "true"
    HOST = "0.0.0.0"
    PORT = int(os.getenv("PORT", "5001"))
