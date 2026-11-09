from flask import Blueprint, render_template, current_app, abort
from requests.exceptions import RequestException

from services.tmdb_service import TMDBService

# Create the routes blueprint
main = Blueprint("main", __name__)


@main.route("/")
def index():
    tmdb = current_app.extensions["tmdb_service"]
    repository = current_app.extensions["movie_repository"]

    try:
        # Save movies that do not exist in MongoDB
        all_movies = tmdb.get_trending_movies()
        movies = all_movies[:5]  # Limit to the first 5 movies

        # Save movies that do not exist in MongoDB
        for movie in movies:
            repository.save_if_not_exists(movie)

        return render_template(
            "index.html",
            movies=movies,
            image_url=TMDBService.IMAGE_URL
        )

    except RequestException:
        return render_template(
            "index.html",
            movies=[],
            image_url=TMDBService.IMAGE_URL,
            error="Unable to retrieve movies from TMDB."
        ), 503


@main.route("/movie/<int:tmdb_id>")
def movie_details(tmdb_id):
    tmdb = current_app.extensions["tmdb_service"]
    repository = current_app.extensions["movie_repository"]

    try:
        # First, search for the movie in MongoDB
        movie = repository.find_by_tmdb_id(tmdb_id)

        if movie is not None:
            # Movie found in MongoDB
            print(f"Movie found in MongoDB: {movie.title}")

        else:
            # Movie not found: retrieve it from TMDB
            print(f"Movie not found in MongoDB: {tmdb_id}")

            movie = tmdb.get_movie_details(tmdb_id)

            # Save the new movie in MongoDB
            repository.save_if_not_exists(movie)

        return render_template(
            "movie.html",
            movie=movie,
            image_url=TMDBService.IMAGE_URL,
            backdrop_url=TMDBService.BACKDROP_URL
        )

    except RequestException:
        abort(
            503,
            description="Unable to retrieve movie details from TMDB."
        )