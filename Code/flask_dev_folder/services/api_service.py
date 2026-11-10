
import os
import requests


class APIService:

    BASE_URL = os.getenv(
        "API_BASE_URL",
        "http://127.0.0.1:5001"
    )

    IMAGE_URL = "https://image.tmdb.org/t/p/w500"
    BACKDROP_URL = "https://image.tmdb.org/t/p/original"

    def __init__(self):
        self.session = requests.Session()

    def _request(self, endpoint, params=None):

        url = f"{self.BASE_URL}{endpoint}"

        response = self.session.get(
            url,
            params=params,
            timeout=15
        )

        response.raise_for_status()

        return response.json()

    def get_home(self):
        return self._request("/api/home")

    def search(self, query):
        return self._request(
            "/api/search",
            params={"q": query}
        )

    def get_movie(self, tmdb_id):
        return self._request(
            f"/api/movies/{tmdb_id}"
        )

    def get_tvshow(self, tmdb_id):
        return self._request(
            f"/api/tvshows/{tmdb_id}"
        )
