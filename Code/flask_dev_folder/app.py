from flask import Flask, render_template
from dotenv import load_dotenv
from config import Config
from services.tmdb_service import TMDBService
import requests
from requests.exceptions import RequestException
load_dotenv()

app = Flask(__name__)

tmdb = TMDBService()


@app.route("/")
def index():

    try:
        trending_movies = tmdb.get_trending_movies()
        error = None

    except Exception as e:
        trending_movies = []
        error = "Impossible de récupérer les films tendances."

        print(f"TMDB Error: {e}")

    return render_template(
        "index.html",
        movies=trending_movies,
        error=error,
        image_url=TMDBService.IMAGE_URL
    )

@app.route("/movie/<int:tmdb_id>")
def movie_details(tmdb_id):

    try:
        movie = tmdb.get_movie_details(tmdb_id)

    except requests.exceptions.HTTPError as e:
        if e.response is not None and e.response.status_code == 404:
            abort(404)
        abort(502)

    except RequestException as e:
        print(f"TMDB Error: {e}")
        abort(502)

    # Récupération de la bande-annonce
    try:
        trailer = tmdb.get_movie_trailer(tmdb_id)

    except RequestException as e:
        print(f"Trailer Error: {e}")
        trailer = None

    return render_template(
        "movie.html",
        movie=movie,
        trailer=trailer,
        image_url=TMDBService.IMAGE_URL,
        backdrop_url=TMDBService.BACKDROP_URL
    )

if __name__ == "__main__":
    app.run(
        host=Config.HOST,
        port=Config.PORT,
        debug=Config.DEBUG
    )