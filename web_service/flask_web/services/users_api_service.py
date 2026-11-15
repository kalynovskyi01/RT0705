
import os
import requests


class UsersAPIService:

    def __init__(self):
        self.base_url = os.getenv(
            "USERS_API_URL"
        )

        self.api_key = os.getenv("USERS_API_SECRET")

        self.session = requests.Session()

    def _request(self, method, endpoint, data=None, user_id=None):
        headers = {
            "X-API-Key": self.api_key
        }

        if user_id:
            headers["X-User-ID"] = user_id

        try:
            response = self.session.request(
                method,
                f"{self.base_url}{endpoint}",
                json=data,
                headers=headers,
                timeout=10
            )

            try:
                result = response.json()
            except ValueError:
                result = {"error": "Invalid response from Users API"}

            return result, response.status_code

        except requests.RequestException:
            return {"error": "Users API is unavailable"}, 503

    def register(self, data):
        return self._request(
            "POST",
            "/api/users/register",
            data=data
        )

    def login(self, data):
        return self._request(
            "POST",
            "/api/users/login",
            data=data
        )

    def get_profile(self, user_id):
        return self._request(
            "GET",
            "/api/users/me",
            user_id=user_id
        )

    def update_profile(self, user_id, data):
        return self._request(
            "PUT",
            "/api/users/me",
            data=data,
            user_id=user_id
        )

    def change_password(self, user_id, data):
        return self._request(
            "PUT",
            "/api/users/me/password",
            data=data,
            user_id=user_id
        )

    def delete_account(self, user_id):
        return self._request(
            "DELETE",
            "/api/users/me",
            user_id=user_id
        )

    def get_favorites(self, user_id):
        return self._request(
            "GET",
            "/api/users/me/favorites",
            user_id=user_id
        )

    def add_favorite(self, user_id, category, tmdb_id):
        return self._request(
            "POST",
            f"/api/users/me/favorites/{category}/{tmdb_id}",
            user_id=user_id
        )

    def remove_favorite(self, user_id, category, tmdb_id):
        return self._request(
            "DELETE",
            f"/api/users/me/favorites/{category}/{tmdb_id}",
            user_id=user_id
        )
