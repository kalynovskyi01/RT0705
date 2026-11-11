
from flask import Blueprint, render_template, current_app, abort, request
from requests.exceptions import RequestException

from services.api_service import APIService


main = Blueprint("main", __name__)


@main.route("/")
def index():

    api = current_app.extensions["api_service"]

    try:
        data = api.get_home()

        movies = data.get("movies", [])[:5]
        tvshows = data.get("tvshows", [])[:5]

        return render_template(
            "index.html",
            movies=movies,
            tvshows=tvshows,
            image_url=APIService.IMAGE_URL
        )

    except RequestException:
        return render_template(
            "index.html",
            movies=[],
            tvshows=[],
            image_url=APIService.IMAGE_URL,
            error="Unable to retrieve content from API."
        ), 503


@main.route("/movie/<int:tmdb_id>")
def movie_details(tmdb_id):

    api = current_app.extensions["api_service"]

    try:
        movie = api.get_movie(tmdb_id)

        if not movie:
            abort(404, description="Movie not found.")

        return render_template(
            "movie.html",
            movie=movie,
            image_url=APIService.IMAGE_URL,
            backdrop_url=APIService.BACKDROP_URL
        )

    except RequestException:
        abort(
            503,
            description="Unable to retrieve movie details from API."
        )


@main.route("/tvshow/<int:tmdb_id>")
def tvshow_details(tmdb_id):

    api = current_app.extensions["api_service"]

    try:
        tvshow = api.get_tvshow(tmdb_id)

        if not tvshow:
            abort(404, description="TV show not found.")

        return render_template(
            "tvshow.html",
            tvshow=tvshow,
            image_url=APIService.IMAGE_URL,
            backdrop_url=APIService.BACKDROP_URL
        )

    except RequestException:
        abort(
            503,
            description="Unable to retrieve TV show details from API."
        )


@main.route("/search")
def search():

    query = request.args.get("q", "").strip()

    movies = []
    tvshows = []
    error = None

    if query:

        api = current_app.extensions["api_service"]

        try:
            data = api.search(query)

            movies = data.get("movies", [])
            tvshows = data.get("tvshows", [])

            error = data.get("warning")

        except RequestException:
            error = "Unable to retrieve search results from API."

    return render_template(
        "search.html",
        movies=movies,
        tvshows=tvshows,
        query=query,
        image_url=APIService.IMAGE_URL,
        error=error
    )
