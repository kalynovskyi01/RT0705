import os
import requests

from datetime import datetime
from models.movie import Movie, Genre


class TMDBService:

    BASE_URL = "https://api.themoviedb.org/3"
    IMAGE_URL = "https://image.tmdb.org/t/p/w500"
    BACKDROP_URL = "https://image.tmdb.org/t/p/original"
    def __init__(self):
        self.headers = {
            "Authorization": f"Bearer {os.getenv('TMDB_API_TOKEN')}",
            "accept": "application/json"
        }
## Get trending movies from tmdb api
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
    def get_movie_details(self, tmdb_id):

        # 1. Récupérer les informations du film
        url = f"{self.BASE_URL}/movie/{tmdb_id}"

        response = requests.get(
            url,
            headers=self.headers,
            params={"language": "en-US"},
            timeout=10
        )

        response.raise_for_status()

        data = response.json()

        # 2. Récupérer le réalisateur
        directed_by = self._get_director(tmdb_id)

        # 3. Convertir la date
        release_date = None

        if data.get("release_date"):
            release_date = datetime.strptime(
                data["release_date"], "%Y-%m-%d"
            ).date()

        # 4. Convertir les genres
        genres = [
            Genre(
                id=genre["id"],
                name=genre["name"]
            )
            for genre in data.get("genres", [])
        ]

        # 5. Construire notre objet Movie
        movie = Movie(
            id=None,
            tmdb_id=data["id"],
            adult=data.get("adult", False),
            title=data.get("title", ""),
            original_title=data.get("original_title", ""),
            overview=data.get("overview", ""),
            release_date=release_date,
            poster_path=data.get("poster_path"),
            vote_average=data.get("vote_average", 0),
            original_language=data.get("original_language", ""),
            directed_by=directed_by,
            genres=genres
        )

        return movie

    def _get_director(self, tmdb_id):

        url = f"{self.BASE_URL}/movie/{tmdb_id}/credits"

        response = requests.get(
            url,
            headers=self.headers,
            params={"language": "en-US"},
            timeout=10
        )

        response.raise_for_status()

        data = response.json()

        for person in data.get("crew", []):

            if person.get("job") == "Director":
                return person.get("name")

        return "Unknown"