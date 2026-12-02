import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'une_cle_secrete_par_defaut')

    DEBUG = os.getenv("FLASK_DEBUG", "false").lower() == "true"
  
