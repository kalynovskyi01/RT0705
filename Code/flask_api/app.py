
from dotenv import load_dotenv
from flask import Flask, jsonify

from config import Config
from services.tmdb_service import TMDBService
from repositories.movie_repository import MovieRepository
from repositories.tvshow_repository import TVShowRepository
from routes import main

load_dotenv()


def create_app():
    app = Flask(__name__)

    # Configuration
    app.config.from_object(Config)

    # Initialisation des services
    app.extensions["tmdb_service"] = TMDBService()

    # Initialisation des repositories MongoDB
    movie_repository = MovieRepository(
        Config.MONGO_URI,
        Config.MONGO_DATABASE
    )

    tvshow_repository = TVShowRepository(
        Config.MONGO_URI,
        Config.MONGO_DATABASE
    )

    app.extensions["movie_repository"] = movie_repository
    app.extensions["tvshow_repository"] = tvshow_repository

    # Enregistrement des routes API
    app.register_blueprint(main)

    # Gestion des erreurs HTTP au format JSON
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            "error": "Resource not found."
        }), 404

    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({
            "error": "Internal server error."
        }), 500

    return app


if __name__ == "__main__":
    app = create_app()

    app.run(
        host=Config.HOST,
        port=Config.PORT,
        debug=Config.DEBUG
    )
