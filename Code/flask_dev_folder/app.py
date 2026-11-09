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

        return render_template(
            "movie.html",
            movie=movie,
            image_url=TMDBService.IMAGE_URL,
            backdrop_url=TMDBService.BACKDROP_URL
        )

    except requests.exceptions.RequestException as error:
        return render_template(
            "movie.html",
            movie=None,
            error=str(error)
        ), 500
        
if __name__ == "__main__":
    app.run(
        host=Config.HOST,
        port=Config.PORT,
        debug=Config.DEBUG
    )