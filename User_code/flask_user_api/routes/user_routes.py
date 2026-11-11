
import os
from functools import wraps

from flask import Blueprint, request, jsonify

from services.user_service import UserService


user_bp = Blueprint("users", __name__, url_prefix="/api/users")


def require_api_key(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        api_key = request.headers.get("X-API-Key")
        expected_key = os.getenv("USERS_API_SECRET")

        if not expected_key or api_key != expected_key:
            return jsonify({"error": "Unauthorized"}), 401

        return f(*args, **kwargs)

    return decorated


def get_user_id():
    """Get the authenticated user ID forwarded by the Flask Web app."""
    return request.headers.get("X-User-ID")


def require_user(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        user_id = get_user_id()

        if not user_id:
            return jsonify({"error": "User authentication required."}), 401

        return f(*args, **kwargs)

    return decorated


# REGISTER
@user_bp.route("/register", methods=["POST"])
@require_api_key
def register():
    data = request.get_json(silent=True) or {}

    result, status = UserService.register(
        username=data.get("username", ""),
        email=data.get("email", ""),
        password=data.get("password", ""),
        first_name=data.get("first_name", ""),
        last_name=data.get("last_name", "")
    )

    return jsonify(result), status


# LOGIN
@user_bp.route("/login", methods=["POST"])
@require_api_key
def login():
    data = request.get_json(silent=True) or {}

    result, status = UserService.login(
        email=data.get("email", ""),
        password=data.get("password", "")
    )

    return jsonify(result), status


# GET PROFILE
@user_bp.route("/me", methods=["GET"])
@require_api_key
@require_user
def get_profile():
    result, status = UserService.get_profile(get_user_id())
    return jsonify(result), status


# UPDATE PROFILE
@user_bp.route("/me", methods=["PUT"])
@require_api_key
@require_user
def update_profile():
    data = request.get_json(silent=True) or {}

    result, status = UserService.update_profile(
        get_user_id(),
        data
    )

    return jsonify(result), status


# CHANGE PASSWORD
@user_bp.route("/me/password", methods=["PUT"])
@require_api_key
@require_user
def change_password():
    data = request.get_json(silent=True) or {}

    result, status = UserService.change_password(
        get_user_id(),
        data.get("current_password", ""),
        data.get("new_password", "")
    )

    return jsonify(result), status


# DELETE ACCOUNT
@user_bp.route("/me", methods=["DELETE"])
@require_api_key
@require_user
def delete_account():
    result, status = UserService.delete_account(get_user_id())
    return jsonify(result), status


# GET FAVORITES
@user_bp.route("/me/favorites", methods=["GET"])
@require_api_key
@require_user
def get_favorites():
    result, status = UserService.get_favorites(get_user_id())
    return jsonify(result), status


# ADD FAVORITE
@user_bp.route("/me/favorites/<category>/<int:tmdb_id>", methods=["POST"])
@require_api_key
@require_user
def add_favorite(category, tmdb_id):
    result, status = UserService.add_favorite(
        get_user_id(),
        category,
        tmdb_id
    )

    return jsonify(result), status


# REMOVE FAVORITE
@user_bp.route("/me/favorites/<category>/<int:tmdb_id>", methods=["DELETE"])
@require_api_key
@require_user
def remove_favorite(category, tmdb_id):
    result, status = UserService.remove_favorite(
        get_user_id(),
        category,
        tmdb_id
    )

    return jsonify(result), status
