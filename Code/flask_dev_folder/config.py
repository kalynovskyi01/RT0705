import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'une_cle_secrete_par_defaut')
    TMDB_API_KEY = os.getenv('TMDB_API_KEY')
    TMDB_BASE_URL = 'https://api.themoviedb.org/3'
    
    DEBUG = os.getenv("FLASK_DEBUG", "false").lower() == "true"
    HOST = "0.0.0.0"
    PORT = 5000
