
from flask import Flask, jsonify
from dotenv import load_dotenv
from config import Config
from routes.user_routes import user_bp

load_dotenv()

app = Flask(__name__)

app.register_blueprint(user_bp)


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "Users API is running"}), 200


if __name__ == "__main__":
    app.run(host=Config.HOST, debug=Config.DEBUG)
