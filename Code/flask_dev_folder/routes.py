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
        # Chercher d'abord dans MongoDB
        movie = repository.find_by_tmdb_id(tmdb_id)

        if movie is not None:
            print(f"[MONGODB] Movie found: {movie.title}")

            # Film fictif ou local : ne pas appeler TMDB
            if tmdb_id == 0:
                return render_template(
                    "movie.html",
                    movie=movie,
                    image_url=TMDBService.IMAGE_URL,
                    backdrop_url=TMDBService.BACKDROP_URL
                )

        else:
            print(f"[MONGODB] Movie not found: {tmdb_id}")

            if tmdb_id == 0:
                abort(404, description="Movie not found.")

        # Pour les vrais films, récupérer les détails TMDB
        movie = tmdb.get_movie_details(tmdb_id)

        # Enregistrer le film dans MongoDB s'il n'existe pas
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
        # Chercher d'abord dans MongoDB
        tvshow = repository.find_by_tmdb_id(tmdb_id)

        if tvshow is not None:
            print(f"[MONGODB] TV Show found: {tvshow.name}")

            # Série fictive ou locale : ne pas appeler TMDB
            if tmdb_id == 0:
                return render_template(
                    "tvshow.html",
                    tvshow=tvshow,
                    image_url=TMDBService.IMAGE_URL,
                    backdrop_url=TMDBService.BACKDROP_URL
                )

        else:
            print(f"[MONGODB] TV Show not found: {tmdb_id}")

            if tmdb_id == 0:
                abort(404, description="TV show not found.")

        # Pour les vraies séries, récupérer les détails TMDB
        detailed_tvshow = tmdb.get_tvshow_details(tmdb_id)

        # Mettre à jour MongoDB
        tvshow = repository.update(detailed_tvshow)

        print(f"[TMDB] Details updated: {tvshow.name}")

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
        # 1. Recherche dans MongoDB
        movie_repository = current_app.extensions["movie_repository"]
        tvshow_repository = current_app.extensions["tvshow_repository"]

        movies = movie_repository.search_by_title(query)
        tvshows = tvshow_repository.search_by_name(query)

        # 2. Recherche complémentaire dans TMDB
        tmdb = current_app.extensions["tmdb_service"]

        try:
            tmdb_movies = tmdb.search_movies(query)
            tmdb_tvshows = tmdb.search_tvshows(query)

            # 3. Fusion : les résultats MongoDB sont prioritaires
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
            error = "Les résultats locaux sont affichés, mais TMDB est indisponible."

    return render_template(
        "search.html",
        movies=movies,
        tvshows=tvshows,
        query=query,
        image_url=TMDBService.IMAGE_URL,
        error=error
    )
