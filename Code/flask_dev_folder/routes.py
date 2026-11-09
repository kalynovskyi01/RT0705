from flask import Blueprint, render_template, current_app, abort
from requests.exceptions import RequestException

from services.tmdb_service import TMDBService

# Create the routes blueprint
main = Blueprint("main", __name__)


@main.route("/")
def index():
    tmdb = current_app.extensions["tmdb_service"]

    try:
        all_movies = tmdb.get_trending_movies()
        movies = all_movies[:5]  # Limit to the first 5 movies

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

    try:
        movie = tmdb.get_movie_details(tmdb_id)

        return render_template(
            "movie.html",
            movie=movie,
            image_url=TMDBService.IMAGE_URL,
            backdrop_url=TMDBService.BACKDROP_URL
        )

    except RequestException:
        abort(503, description="Unable to retrieve movie details from TMDB.")