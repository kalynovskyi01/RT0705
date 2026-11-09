from dotenv import load_dotenv

# Load environment variables before importing application modules
load_dotenv()

from flask import Flask
from config import Config
from services.tmdb_service import TMDBService
from repositories.movie_repository import MovieRepository
from routes import main


def create_app():
    # Create the Flask application
    app = Flask(__name__)

    # Load application configuration
    app.config.from_object(Config)

    # Initialize the TMDB service
    app.extensions["tmdb_service"] = TMDBService()

    # Initialize MongoDB repository
    movie_repository = MovieRepository(
        Config.MONGO_URI,
        Config.MONGO_DATABASE
    )

    # Register application service
    app.extensions["movie_repository"] = movie_repository

    # Register application routes
    app.register_blueprint(main)

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(
        host=Config.HOST,
        port=Config.PORT,
        debug=Config.DEBUG
    )