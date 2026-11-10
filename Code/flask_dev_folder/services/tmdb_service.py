import os
import requests

from datetime import datetime

from models.movie import Movie, Genre
from models.tvshow import TVShow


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

    # Send a request to TMDB
    def _request(self, endpoint, params=None):

        url = f"{self.BASE_URL}{endpoint}"

        response = self.session.get(
            url,
            params=params,
            timeout=10
        )

        response.raise_for_status()

        return response.json()

    # Convert a date string into a Python date object
    def _parse_date(self, date_string):

        if not date_string:
            return None

        try:
            return datetime.strptime(
                date_string, "%Y-%m-%d"
            ).date()

        except ValueError:
            return None

    # Retrieve trending movies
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

    # Search movies by title
    def search_movies(self, query):

        data = self._request(
            "/search/movie",
            params={
                "query": query,
                "language": "en-US",
                "include_adult": False
            }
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

        # Search TV shows by name
    def search_tvshows(self, query):

        data = self._request(
            "/search/tv",
            params={
                "query": query,
                "language": "en-US",
                "include_adult": False
            }
        )

        tvshows = []

        for item in data.get("results", []):

            tvshow = TVShow(
                id=None,
                tmdb_id=item["id"],
                adult=item.get("adult", False),
                name=item.get("name", ""),
                original_name=item.get("original_name", ""),
                overview=item.get("overview", ""),
                first_air_date=self._parse_date(
                    item.get("first_air_date")
                ),
                poster_path=item.get("poster_path"),
                vote_average=item.get("vote_average", 0),
                original_language=item.get("original_language", "")
            )

            tvshows.append(tvshow)

        return tvshows
    
    # Retrieve movie details, credits and videos
    def get_movie_details(self, tmdb_id):

        data = self._request(
            f"/movie/{tmdb_id}",
            params={
                "language": "en-US",
                "append_to_response": "credits,videos"
            }
        )

        # Retrieve director
        directed_by = self._get_director(
            data.get("credits", {})
        )

        # Retrieve trailer
        trailer_path = self._get_trailer(
            data.get("videos", {})
        )

        # Retrieve genres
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
            trailer_path=trailer_path,
            vote_average=data.get("vote_average", 0),
            original_language=data.get("original_language", ""),
            directed_by=directed_by,
            genres=genres
        )

        return movie

    # Retrieve trending TV shows
    def get_trending_tvshows(self):

        data = self._request(
            "/trending/tv/day",
            params={"language": "en-US"}
        )

        tvshows = []

        for item in data.get("results", []):

            tvshow = TVShow(
                id=None,
                tmdb_id=item["id"],
                adult=item.get("adult", False),
                name=item.get("name", ""),
                original_name=item.get("original_name", ""),
                overview=item.get("overview", ""),
                first_air_date=self._parse_date(
                    item.get("first_air_date")
                ),
                poster_path=item.get("poster_path"),
                vote_average=item.get("vote_average", 0),
                original_language=item.get("original_language", "")
            )

            tvshows.append(tvshow)

        return tvshows

    # Retrieve TV show details, creators and videos
    def get_tvshow_details(self, tmdb_id):

        data = self._request(
            f"/tv/{tmdb_id}",
            params={
                "language": "en-US",
                "append_to_response": "videos"
            }
        )

        # Retrieve trailer
        trailer_path = self._get_trailer(
            data.get("videos", {})
        )

        # Retrieve genres
        genres = [
            Genre(
                id=genre["id"],
                name=genre["name"]
            )
            for genre in data.get("genres", [])
        ]

        # Retrieve creators
        created_by = [
            creator.get("name", "")
            for creator in data.get("created_by", [])
            if creator.get("name")
        ]

        tvshow = TVShow(
            id=None,
            tmdb_id=data["id"],
            adult=data.get("adult", False),
            name=data.get("name", ""),
            original_name=data.get("original_name", ""),
            overview=data.get("overview", ""),
            first_air_date=self._parse_date(
                data.get("first_air_date")
            ),
            poster_path=data.get("poster_path"),
            trailer_path=trailer_path,
            vote_average=data.get("vote_average", 0),
            original_language=data.get("original_language", ""),
            created_by=created_by,
            genres=genres
        )

        return tvshow

    # Extract director from movie credits
    def _get_director(self, credits):

        for person in credits.get("crew", []):

            if person.get("job") == "Director":
                return person.get("name")

        return "Unknown"

    # Extract YouTube trailer
    def _get_trailer(self, videos_data):

        videos = videos_data.get("results", [])

        trailers = [
            video for video in videos
            if video.get("site") == "YouTube"
            and video.get("type") == "Trailer"
            and video.get("key")
        ]

        if not trailers:
            return None

        trailers.sort(
            key=lambda video: video.get("official", False),
            reverse=True
        )

        return trailers[0].get("key")
