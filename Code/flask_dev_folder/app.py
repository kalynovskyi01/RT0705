from flask import Flask, render_template
from dotenv import load_dotenv
from config import Config
from services.tmdb_service import TMDBService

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


if __name__ == "__main__":
    app.run(
        host=Config.HOST,
        port=Config.PORT,
        debug=Config.DEBUG
    )