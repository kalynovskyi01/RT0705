from flask import (
    Blueprint, render_template, current_app,
    abort, request, redirect, url_for,
    session, flash
)
from requests.exceptions import RequestException
from services.api_service import APIService


main = Blueprint("main", __name__)


def is_favorite(category, tmdb_id):
    """Indique si le contenu est dans les favoris de l'utilisateur connecté."""
    user_id = session.get("user_id")

    if not user_id:
        return False

    users_api = current_app.extensions["users_api_service"]
    result, status = users_api.get_favorites(user_id)

    if status != 200:
        return False

    return tmdb_id in result.get("favorites", {}).get(category, [])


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
            is_favorite=is_favorite("movies", tmdb_id),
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
            is_favorite=is_favorite("tvshows", tmdb_id),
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

@main.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":
        data = {
            "username": request.form.get("username", "").strip(),
            "email": request.form.get("email", "").strip(),
            "password": request.form.get("password", ""),
            "first_name": request.form.get("first_name", "").strip(),
            "last_name": request.form.get("last_name", "").strip()
        }

        users_api = current_app.extensions["users_api_service"]
        result, status = users_api.register(data)

        if status == 201:
            flash("Registration successful. You can now log in.", "success")
            return redirect(url_for("main.login"))

        flash(result.get("error", "Registration failed."), "error")

    return render_template("register.html")

@main.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":
        data = {
            "email": request.form.get("email", "").strip(),
            "password": request.form.get("password", "")
        }

        users_api = current_app.extensions["users_api_service"]
        result, status = users_api.login(data)

        if status == 200:
            user = result.get("user", {})

            session.clear()
            session["user_id"] = user.get("id")
            session["username"] = user.get("username")

            flash("Welcome back!", "success")
            return redirect(url_for("main.index"))

        flash(result.get("error", "Invalid email or password."), "error")

    return render_template("login.html")

@main.route("/logout")
def logout():

    session.clear()
    flash("You have been logged out.", "success")

    return redirect(url_for("main.index"))

@main.route("/profile")
def profile():

    if "user_id" not in session:
        return redirect(url_for("main.login"))

    users_api = current_app.extensions["users_api_service"]

    result, status = users_api.get_profile(session["user_id"])

    if status != 200:
        flash("Unable to retrieve your profile.", "error")
        return redirect(url_for("main.index"))

    return render_template(
        "profile.html",
        user=result.get("user")
    )  


@main.route("/favorites")
def favorites():
    if not session.get("user_id"):
        flash("Please log in to view your favorites.", "warning")
        return redirect(url_for("main.login"))

    users_api = current_app.extensions["users_api_service"]
    api_service = current_app.extensions["api_service"]

    result, status = users_api.get_favorites(session["user_id"])

    if status != 200:
        flash("Unable to load your favorites.", "error")
        return redirect(url_for("main.index"))

    favorites_data = result.get("favorites", {})

    movies = []
    tvshows = []

    for tmdb_id in favorites_data.get("movies", []):
        try:
            movie = api_service.get_movie(tmdb_id)
            if movie:
                movie["tmdb_id"] = int(tmdb_id)
                movies.append(movie)
        except Exception:
            continue

    for tmdb_id in favorites_data.get("tvshows", []):
        try:
            tvshow = api_service.get_tvshow(tmdb_id)
            if tvshow:
                tvshow["tmdb_id"] = int(tmdb_id)
                tvshows.append(tvshow)
        except Exception:
            continue

    return render_template(
        "favorites.html",
        movies=movies,
        tvshows=tvshows,
        image_url=APIService.IMAGE_URL
    )

@main.route("/favorites/add/<category>/<int:tmdb_id>", methods=["POST"])
def add_favorite(category, tmdb_id):

    if not session.get("user_id"):
        flash("Please log in to add favorites.", "warning")
        return redirect(url_for("main.login"))

    if category not in ["movies", "tvshows"]:
        flash("Invalid favorite category.", "error")
        return redirect(url_for("main.index"))

    users_api = current_app.extensions["users_api_service"]

    result, status = users_api.add_favorite(
        session["user_id"],
        category,
        tmdb_id
    )

    if status == 200:
        flash("Added to favorites successfully!", "success")
    else:
        flash(result.get("error", "Unable to add favorite."), "error")

    if category == "movies":
        return redirect(url_for("main.movie_details", tmdb_id=tmdb_id))

    return redirect(url_for("main.tvshow_details", tmdb_id=tmdb_id))
@main.route(
    "/favorites/remove/<category>/<int:tmdb_id>",
    methods=["POST"]
)
def remove_favorite(category, tmdb_id):

    if "user_id" not in session:
        return redirect(url_for("main.login"))

    if category not in ["movies", "tvshows"]:
        abort(400)

    users_api = current_app.extensions["users_api_service"]

    result, status = users_api.remove_favorite(
        session["user_id"],
        category,
        tmdb_id
    )

    if status in (200, 204):
        flash("Removed from your favorites.", "success")
    else:
        flash(result.get("error", "Unable to remove favorite."), "error")

    return redirect(request.referrer or url_for("main.favorites"))
