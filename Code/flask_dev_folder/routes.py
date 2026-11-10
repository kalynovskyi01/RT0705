from flask import Blueprint, render_template, current_app, abort
from requests.exceptions import RequestException
from flask import request
from services.tmdb_service import TMDBService


# Create the routes blueprint
main = Blueprint("main", __name__)


@main.route("/")
def index():
    tmdb = current_app.extensions["tmdb_service"]
    repository = current_app.extensions["movie_repository"]
    tvshow_repository = current_app.extensions["tvshow_repository"]

    try:
        # Save movies that do not exist in MongoDB
        all_movies = tmdb.get_trending_movies()
        movies = all_movies[:5]  # Limit to the first 5 movies

        # Save tvshows that do not exist in MongoDB
        all_tvshows = tmdb.get_trending_tvshows()
        tvshows = all_tvshows[:5]  # Limit to the first 5 tvshows

        # Save movies that do not exist in MongoDB
        for movie in movies:
            repository.save_if_not_exists(movie)

        # Save tvshows that do not exist in MongoDB
        for tvshow in tvshows:
            tvshow_repository.save_if_not_exists(tvshow)

        return render_template(
            "index.html",
            movies=movies,
            tvshows=tvshows,
            image_url=TMDBService.IMAGE_URL
        )

    except RequestException:
        return render_template(
            "index.html",
            movies=[],
            tvshows=[],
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



@main.route("/tvshow/<int:tmdb_id>")
def tvshow_details(tmdb_id):
    tmdb = current_app.extensions["tmdb_service"]
    repository = current_app.extensions["tvshow_repository"]

    try:
        tvshow = repository.find_by_tmdb_id(tmdb_id)

        if tvshow is None:
            print(f"[MONGODB] TV Show not found: {tmdb_id}")
        else:
            print(f"[MONGODB] TV Show found: {tvshow.name}")

        # Retrieve complete information from TMDB
        detailed_tvshow = tmdb.get_tvshow_details(tmdb_id)

        # Insert or update MongoDB
        tvshow = repository.update(detailed_tvshow)

        print(f"[TMDB] Details updated: {tvshow.name}")
        print(f"[TMDB] Creators: {tvshow.created_by}")
        print(f"[TMDB] Genres: {tvshow.genres}")
        print(f"[TMDB] Trailer: {tvshow.trailer_path}")

        return render_template(
            "tvshow.html",
            tvshow=tvshow,
            image_url=TMDBService.IMAGE_URL,
            backdrop_url=TMDBService.BACKDROP_URL
        )

    except RequestException:
        abort(
            503,
            description="Unable to retrieve TV show details from TMDB."
        )

@main.route("/search")
def search():
    query = request.args.get("q", "").strip()

    movies = []
    tvshows = []
    error = None

    if query:
        tmdb = current_app.extensions["tmdb_service"]

        try:
            movies = tmdb.search_movies(query)
            tvshows = tmdb.search_tvshows(query)

        except RequestException:
            error = "Unable to search. Please try again later."

    return render_template(
        "search.html",
        movies=movies,
        tvshows=tvshows,
        query=query,
        image_url=TMDBService.IMAGE_URL,
        error=error
    )