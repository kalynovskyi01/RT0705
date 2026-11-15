
from bson import ObjectId
from pymongo.errors import DuplicateKeyError

from models.user import User
from config import users_collection

class UserService:

    @staticmethod
    def register(username, email, password, first_name="", last_name=""):
        # Check required fields
        if not username or not email or not password:
            return {"error": "Username, email and password are required."}, 400

        if len(password) < 8:
            return {"error": "Password must contain at least 8 characters."}, 400

        # Create user document
        user = User.create(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name
        )

        try:
            result = users_collection.insert_one(user)
            user["_id"] = result.inserted_id

            return {"user": User.serialize(user)}, 201

        except DuplicateKeyError:
            return {"error": "Username or email already exists."}, 409

    @staticmethod
    def login(email, password):
        if not email or not password:
            return {"error": "Email and password are required."}, 400

        user = users_collection.find_one({
            "email": email.strip().lower()
        })

        if not user or not User.verify_password(user, password):
            return {"error": "Invalid email or password."}, 401

        if not user.get("is_active", True):
            return {"error": "Account is inactive."}, 403

        return {"user": User.serialize(user)}, 200

    @staticmethod
    def get_profile(user_id):
        user = UserService._find_user(user_id)

        if not user:
            return {"error": "User not found."}, 404

        return {"user": User.serialize(user)}, 200

    @staticmethod
    def update_profile(user_id, data):
        user = UserService._find_user(user_id)

        if not user:
            return {"error": "User not found."}, 404

        allowed_fields = ["first_name", "last_name", "avatar"]

        updates = {
            f"profile.{field}": data[field]
            for field in allowed_fields
            if field in data
        }

        if "username" in data:
            username = data["username"].strip()

            if not username:
                return {"error": "Username cannot be empty."}, 400

            updates["username"] = username

        if "email" in data:
            email = data["email"].strip().lower()

            if not email:
                return {"error": "Email cannot be empty."}, 400

            updates["email"] = email

        if not updates:
            return {"error": "No valid fields provided."}, 400

        try:
            users_collection.update_one(
                {"_id": ObjectId(user_id)},
                {"$set": updates}
            )
        except DuplicateKeyError:
            return {"error": "Username or email already exists."}, 409

        return UserService.get_profile(user_id)

    @staticmethod
    def change_password(user_id, current_password, new_password):
        user = UserService._find_user(user_id)

        if not user:
            return {"error": "User not found."}, 404

        if not User.verify_password(user, current_password):
            return {"error": "Current password is incorrect."}, 401

        if not new_password or len(new_password) < 8:
            return {"error": "New password must contain at least 8 characters."}, 400

        users_collection.update_one(
            {"_id": ObjectId(user_id)},
            {
                "$set": {
                    "password_hash": User.create(
                        user["username"],
                        user["email"],
                        new_password
                    )["password_hash"]
                }
            }
        )

        return {"message": "Password updated successfully."}, 200

    @staticmethod
    def delete_account(user_id):
        result = users_collection.delete_one({
            "_id": ObjectId(user_id)
        })

        if result.deleted_count == 0:
            return {"error": "User not found."}, 404

        return {"message": "Account deleted successfully."}, 200

    @staticmethod
    def get_favorites(user_id):
        user = UserService._find_user(user_id)

        if not user:
            return {"error": "User not found."}, 404

        return {"favorites": user.get("favorites", {})}, 200

    @staticmethod
    def add_favorite(user_id, category, tmdb_id):
        if category not in ["movies", "tvshows"]:
            return {"error": "Invalid favorite category."}, 400

        try:
            tmdb_id = int(tmdb_id)
        except (ValueError, TypeError):
            return {"error": "Invalid TMDB ID."}, 400

        if tmdb_id <= 0:
            return {"error": "Invalid TMDB ID."}, 400

        result = users_collection.update_one(
            {"_id": ObjectId(user_id)},
            {"$addToSet": {f"favorites.{category}": tmdb_id}}
        )

        if result.matched_count == 0:
            return {"error": "User not found."}, 404

        return {"message": "Favorite added successfully."}, 200

    @staticmethod
    def remove_favorite(user_id, category, tmdb_id):
        if category not in ["movies", "tvshows"]:
            return {"error": "Invalid favorite category."}, 400

        try:
            tmdb_id = int(tmdb_id)
        except (ValueError, TypeError):
            return {"error": "Invalid TMDB ID."}, 400

        result = users_collection.update_one(
            {"_id": ObjectId(user_id)},
            {"$pull": {f"favorites.{category}": tmdb_id}}
        )

        if result.matched_count == 0:
            return {"error": "User not found."}, 404

        return {"message": "Favorite removed successfully."}, 200

    @staticmethod
    def _find_user(user_id):
        try:
            return users_collection.find_one({
                "_id": ObjectId(user_id)
            })
        except (ValueError, TypeError):
            return None
