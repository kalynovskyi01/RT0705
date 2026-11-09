
import os
import requests

from datetime import datetime
from models.movie import Movie, Genre


class TMDBService:

    BASE_URL = "https://api.themoviedb.org/3"
    IMAGE_URL = "https://image.tmdb.org/t/p/w500"
    BACKDROP_URL = "https://image.tmdb.org/t/p/original"

    def __init__(self):

        token = os.getenv("TMDB_API_TOKEN")

        if not token:
            raise ValueError("TMDB_API_TOKEN is not configured")

        self.headers = {
            "Authorization": f"Bearer {token}",
            "accept": "application/json"
        }

        self.session = requests.Session()
        self.session.headers.update(self.headers)

    # Generic method for TMDB requests
    def _request(self, endpoint, params=None):

        url = f"{self.BASE_URL}{endpoint}"

        response = self.session.get(
            url,
            params=params,
            timeout=10
        )

        response.raise_for_status()

        return response.json()

    # Convert TMDB release date
    def _parse_date(self, date_string):

        if not date_string:
            return None

        try:
            return datetime.strptime(
                date_string, "%Y-%m-%d"
            ).date()

        except ValueError:
            return None

    # Get trending movies
    def get_trending_movies(self):

        data = self._request(
            "/trending/movie/day",
            params={"language": "en-US"}
        )

        movies = []

        for item in data.get("results", []):

            movie = Movie(
                id=None,
                tmdb_id=item["id"],
                adult=item.get("adult", False),
                title=item.get("title", ""),
                original_title=item.get("original_title", ""),
                overview=item.get("overview", ""),
                release_date=self._parse_date(
                    item.get("release_date")
                ),
                poster_path=item.get("poster_path"),
                vote_average=item.get("vote_average", 0),
                original_language=item.get("original_language", "")
            )

            movies.append(movie)

        return movies

    # Get movie details
    def get_movie_details(self, tmdb_id):

        data = self._request(
            f"/movie/{tmdb_id}",
            params={"language": "en-US"}
        )

        credits = self._request(
            f"/movie/{tmdb_id}/credits",
            params={"language": "en-US"}
        )

        # Get director
        directed_by = self._get_director(credits)

        # Get genres
        genres = [
            Genre(
                id=genre["id"],
                name=genre["name"]
            )
            for genre in data.get("genres", [])
        ]

        movie = Movie(
            id=None,
            tmdb_id=data["id"],
            adult=data.get("adult", False),
            title=data.get("title", ""),
            original_title=data.get("original_title", ""),
            overview=data.get("overview", ""),
            release_date=self._parse_date(
                data.get("release_date")
            ),
            poster_path=data.get("poster_path"),
            vote_average=data.get("vote_average", 0),
            original_language=data.get("original_language", ""),
            directed_by=directed_by,
            genres=genres
        )

        return movie

    # Get director from credits
    def _get_director(self, credits):

        for person in credits.get("crew", []):

            if person.get("job") == "Director":
                return person.get("name")

        return "Unknown"

    # Get movie trailer
    def get_movie_trailer(self, tmdb_id):

        data = self._request(
            f"/movie/{tmdb_id}/videos",
            params={"language": "en-US"}
        )

        videos = data.get("results", [])

        # Keep only YouTube trailers
        trailers = [
            video for video in videos
            if video.get("site") == "YouTube"
            and video.get("type") == "Trailer"
        ]

        if not trailers:
            return None

        # Official trailers first
        trailers.sort(
            key=lambda video: video.get("official", False),
            reverse=True
        )

        return trailers[0].get("key")
