from dotenv import load_dotenv
from flask import Flask
from config import Config
from services.tmdb_service import TMDBService
from repositories.movie_repository import MovieRepository
from repositories.tvshow_repository import TVShowRepository
from routes import main


load_dotenv()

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

    tvshow_repository = TVShowRepository(
        Config.MONGO_URI,
        Config.MONGO_DATABASE
    )
    # Register application service
    app.extensions["movie_repository"] = movie_repository
    app.extensions["tvshow_repository"] = tvshow_repository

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