
from flask import Blueprint, current_app, jsonify, request
from requests.exceptions import RequestException

main = Blueprint("main", __name__)


def serialize_item(item):
    """Convertit un objet Movie ou TVShow en dictionnaire JSON."""
    if item is None:
        return None

    if hasattr(item, "__dataclass_fields__"):
        from dataclasses import asdict
        return asdict(item)

    return item


@main.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "service": "flask_api"
    }), 200


@main.route("/api/home", methods=["GET"])
def index():
    tmdb = current_app.extensions["tmdb_service"]
    movie_repository = current_app.extensions["movie_repository"]
    tvshow_repository = current_app.extensions["tvshow_repository"]

    try:
        movies = tmdb.get_trending_movies()[:5]
        tvshows = tmdb.get_trending_tvshows()[:5]

        for movie in movies:
            movie_repository.save_if_not_exists(movie)

        for tvshow in tvshows:
            tvshow_repository.save_if_not_exists(tvshow)

        return jsonify({
            "movies": [serialize_item(movie) for movie in movies],
            "tvshows": [serialize_item(tvshow) for tvshow in tvshows]
        }), 200

    except RequestException:
        return jsonify({
            "error": "Unable to retrieve trending movies and TV shows from TMDB."
        }), 503


@main.route("/api/movies/<int:tmdb_id>", methods=["GET"])
def movie_details(tmdb_id):
    tmdb = current_app.extensions["tmdb_service"]
    repository = current_app.extensions["movie_repository"]

    try:
        movie = repository.find_by_tmdb_id(tmdb_id)

        if movie is not None:
            print(f"[MONGODB] Movie found: {movie.title}")

            if tmdb_id == 0:
                return jsonify(serialize_item(movie)), 200

        else:
            print(f"[MONGODB] Movie not found: {tmdb_id}")

            if tmdb_id == 0:
                return jsonify({"error": "Movie not found."}), 404

        movie = tmdb.get_movie_details(tmdb_id)
        repository.save_if_not_exists(movie)

        return jsonify(serialize_item(movie)), 200

    except RequestException:
        return jsonify({
            "error": "Unable to retrieve movie details from TMDB."
        }), 503


@main.route("/api/tvshows/<int:tmdb_id>", methods=["GET"])
def tvshow_details(tmdb_id):
    tmdb = current_app.extensions["tmdb_service"]
    repository = current_app.extensions["tvshow_repository"]

    try:
        tvshow = repository.find_by_tmdb_id(tmdb_id)

        if tvshow is not None:
            print(f"[MONGODB] TV Show found: {tvshow.name}")

            if tmdb_id == 0:
                return jsonify(serialize_item(tvshow)), 200

        else:
            print(f"[MONGODB] TV Show not found: {tmdb_id}")

            if tmdb_id == 0:
                return jsonify({"error": "TV show not found."}), 404

        detailed_tvshow = tmdb.get_tvshow_details(tmdb_id)
        tvshow = repository.update(detailed_tvshow)

        print(f"[TMDB] Details updated: {tvshow.name}")

        return jsonify(serialize_item(tvshow)), 200

    except RequestException:
        return jsonify({
            "error": "Unable to retrieve TV show details from TMDB."
        }), 503


@main.route("/api/search", methods=["GET"])
def search():
    query = request.args.get("q", "").strip()

    if not query:
        return jsonify({
            "error": "The search parameter 'q' is required."
        }), 400

    movie_repository = current_app.extensions["movie_repository"]
    tvshow_repository = current_app.extensions["tvshow_repository"]
    tmdb = current_app.extensions["tmdb_service"]

    movies = movie_repository.search_by_title(query)
    tvshows = tvshow_repository.search_by_name(query)

    error = None

    try:
        tmdb_movies = tmdb.search_movies(query)
        tmdb_tvshows = tmdb.search_tvshows(query)

        def merge_results(local_results, tmdb_results):
            results = {
                item.tmdb_id: item
                for item in local_results
            }

            for item in tmdb_results:
                results.setdefault(item.tmdb_id, item)

            return list(results.values())

        movies = merge_results(movies, tmdb_movies)
        tvshows = merge_results(tvshows, tmdb_tvshows)

    except RequestException:
        error = "Local results are displayed, but TMDB is unavailable."

    return jsonify({
        "query": query,
        "movies": [serialize_item(movie) for movie in movies],
        "tvshows": [serialize_item(tvshow) for tvshow in tvshows],
        "warning": error
    }), 200
