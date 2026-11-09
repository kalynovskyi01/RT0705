import os
import requests

from datetime import datetime
from models.movie import Movie, Genre


class TMDBService:

    BASE_URL = "https://api.themoviedb.org/3"
    IMAGE_URL = "https://image.tmdb.org/t/p/w500"

    def __init__(self):
        self.headers = {
            "Authorization": f"Bearer {os.getenv('TMDB_API_TOKEN')}",
            "accept": "application/json"
        }

    def get_trending_movies(self):

        url = f"{self.BASE_URL}/trending/movie/day"

        params = {
            "language": "en-US"
        }

        response = requests.get(
            url,
            headers=self.headers,
            params=params,
            timeout=10
        )

        response.raise_for_status()

        data = response.json()

        movies = []

        for item in data.get("results", []):

            release_date = None

            if item.get("release_date"):
                release_date = datetime.strptime(
                    item["release_date"], "%Y-%m-%d"
                ).date()

            movie = Movie(
                id=None,
                tmdb_id=item["id"],
                adult=item.get("adult", False),
                title=item.get("title", ""),
                original_title=item.get("original_title", ""),
                overview=item.get("overview", ""),
                release_date=release_date,
                poster_path=item.get("poster_path"),
                vote_average=item.get("vote_average", 0),
                original_language=item.get("original_language", "")
            )

            movies.append(movie)

        return movies