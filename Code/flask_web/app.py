from flask import Flask
from config import Config
from services.api_service import APIService
from routes import main


def create_app():

    app = Flask(__name__)
    app.config.from_object(Config)

    app.extensions["api_service"] = APIService()

    app.register_blueprint(main)

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(host=Config.HOST, debug=Config.DEBUG)