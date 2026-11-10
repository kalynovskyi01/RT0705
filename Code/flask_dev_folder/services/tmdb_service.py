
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

        # Retrieve the TMDB API token from environment variables
        token = os.getenv("TMDB_API_TOKEN")

        if not token:
            raise ValueError("TMDB_API_TOKEN is not configured")

        # Configure HTTP authentication headers
        self.headers = {
            "Authorization": f"Bearer {token}",
            "accept": "application/json"
        }

        # Create a persistent HTTP session
        self.session = requests.Session()
        self.session.headers.update(self.headers)

    # Send a request to TMDB and return the JSON response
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

    # Retrieve trending movies from TMDB
    def get_trending_movies(self):

        data = self._request(
            "/trending/movie/day",
            params={"language": "en-US"}
        )

        movies = []

        for item in data.get("results", []):

            # Create a Movie object from the API response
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

    # Retrieve movie details, credits and videos in a single request
    def get_movie_details(self, tmdb_id):

        data = self._request(
            f"/movie/{tmdb_id}",
            params={
                "language": "en-US",
                "append_to_response": "credits,videos"
            }
        )

        # Retrieve the director from the movie credits
        directed_by = self._get_director(
            data.get("credits", {})
        )

        # Retrieve the YouTube trailer key
        trailer_path = self._get_trailer(
            data.get("videos", {})
        )

        # Convert TMDB genres into Genre objects
        genres = [
            Genre(
                id=genre["id"],
                name=genre["name"]
            )
            for genre in data.get("genres", [])
        ]

        # Create the Movie object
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

    # Retrieve trending TV shows from TMDB
    def get_trending_tvshows(self):

        data = self._request(
            "/trending/tv/day",
            params={"language": "en-US"}
        )

        tvshows = []

        for item in data.get("results", []):

            # Create a TVShow object from the API response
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

    # Retrieve TV show details and videos in a single request
    def get_tvshow_details(self, tmdb_id):

        data = self._request(
            f"/tv/{tmdb_id}",
            params={
                "language": "en-US",
                "append_to_response": "videos"
            }
        )

        # Retrieve the YouTube trailer key
        trailer_path = self._get_trailer(
            data.get("videos", {})
        )

        # Convert TMDB genres into Genre objects
        genres = [
            Genre(
                id=genre["id"],
                name=genre["name"]
            )
            for genre in data.get("genres", [])
        ]

        # Retrieve the creators' names
        created_by = [
            creator.get("name", "")
            for creator in data.get("created_by", [])
            if creator.get("name")
        ]

        # Create the TVShow object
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

    # Extract the director's name from the movie credits
    def _get_director(self, credits):

        for person in credits.get("crew", []):

            if person.get("job") == "Director":
                return person.get("name")

        return "Unknown"

    # Extract the YouTube trailer key from the videos
    def _get_trailer(self, videos_data):

        videos = videos_data.get("results", [])

        # Keep only YouTube videos classified as trailers
        trailers = [
            video for video in videos
            if video.get("site") == "YouTube"
            and video.get("type") == "Trailer"
        ]

        if not trailers:
            return None

        # Prioritize official trailers
        trailers.sort(
            key=lambda video: video.get("official", False),
            reverse=True
        )

        # Return the YouTube video key
        return trailers[0].get("key")
