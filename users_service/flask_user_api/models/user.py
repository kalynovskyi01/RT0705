
from datetime import datetime, timezone

from werkzeug.security import generate_password_hash, check_password_hash


class User:

    @staticmethod
    def create(username, email, password, first_name="", last_name=""):
        return {
            "username": username.strip(),
            "email": email.strip().lower(),
            "password_hash": generate_password_hash(password),
            "profile": {
                "first_name": first_name.strip(),
                "last_name": last_name.strip(),
                "avatar": None
            },
            "favorites": {
                "movies": [],
                "tvshows": []
            },
            "created_at": datetime.now(timezone.utc),
            "is_active": True
        }

    @staticmethod
    def verify_password(user, password):
        if not user:
            return False

        return check_password_hash(
            user["password_hash"],
            password
        )

    @staticmethod
    def serialize(user):
        """Return public user data without the password hash."""
        if not user:
            return None

        return {
            "id": str(user["_id"]),
            "username": user["username"],
            "email": user["email"],
            "profile": user.get("profile", {}),
            "favorites": user.get("favorites", {}),
            "created_at": user["created_at"].isoformat(),
            "is_active": user.get("is_active", True)
        }
