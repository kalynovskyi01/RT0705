
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "une_cle_secrete_par_defaut")

    # MongoDB
    MONGO_URI = os.getenv("MONGO_URI")
    MONGO_DATABASE = os.getenv("MONGO_DATABASE")

    # Flask API
    DEBUG = os.getenv("FLASK_DEBUG", "false").lower() == "true"

