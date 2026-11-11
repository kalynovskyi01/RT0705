
from pymongo import MongoClient
from models.movie import Movie, Genre
import re


class MovieRepository:

    def __init__(self, mongo_uri, database_name):
        # Connect to MongoDB
        self.client = MongoClient(
            mongo_uri,
            serverSelectionTimeoutMS=5000
        )

        self.database = self.client[database_name]
        self.collection = self.database["movies"]

        # Ensure that each TMDB movie ID is unique
        self.collection.create_index(
            "tmdb_id",
            unique=True
        )

    def save_if_not_exists(self, movie: Movie):
        movie_data = {
            "tmdb_id": movie.tmdb_id,
            "adult": movie.adult,
            "title": movie.title,
            "original_title": movie.original_title,
            "overview": movie.overview,
            "release_date": movie.release_date,
            "poster_path": movie.poster_path,
            "trailer_path": movie.trailer_path,
            "vote_average": movie.vote_average,
            "original_language": movie.original_language,
            "directed_by": movie.directed_by,
            "genres": [
                {
                    "id": genre.id,
                    "name": genre.name
                }
                for genre in movie.genres
            ]
        }

        self.collection.update_one(
            {"tmdb_id": movie.tmdb_id},
            {"$setOnInsert": movie_data},
            upsert=True
        )

        document = self.collection.find_one(
            {"tmdb_id": movie.tmdb_id}
        )

        if document:
            movie.id = str(document["_id"])

        return movie

    def update_movie_details(self, movie: Movie):
        self.collection.update_one(
            {"tmdb_id": movie.tmdb_id},
            {
                "$set": {
                    "genres": [
                        {
                            "id": genre.id,
                            "name": genre.name
                        }
                        for genre in movie.genres
                    ],
                    "directed_by": movie.directed_by,
                    "trailer_path": movie.trailer_path
                }
            }
        )

        document = self.collection.find_one(
            {"tmdb_id": movie.tmdb_id}
        )

        if document:
            movie.id = str(document["_id"])

        return movie

    def _document_to_movie(self, document):
        """Convert a MongoDB document into a Movie object."""

        genres = [
            Genre(
                id=genre["id"],
                name=genre["name"]
            )
            for genre in document.get("genres", [])
        ]

        return Movie(
            id=str(document["_id"]),
            tmdb_id=document["tmdb_id"],
            adult=document.get("adult", False),
            title=document.get("title", ""),
            original_title=document.get("original_title", ""),
            overview=document.get("overview", ""),
            release_date=document.get("release_date"),
            poster_path=document.get("poster_path"),
            vote_average=document.get("vote_average"),
            original_language=document.get("original_language", ""),
            trailer_path=document.get("trailer_path"),
            directed_by=document.get("directed_by"),
            genres=genres
        )

    def find_by_tmdb_id(self, tmdb_id):
        document = self.collection.find_one(
            {"tmdb_id": tmdb_id}
        )

        if document is None:
            return None

        return self._document_to_movie(document)

    def search_by_title(self, query):
        """
        Search movies locally by title or original title.
        Case-insensitive search.
        """

        escaped_query = re.escape(query)

        documents = self.collection.find({
            "$or": [
                {
                    "title": {
                        "$regex": escaped_query,
                        "$options": "i"
                    }
                },
                {
                    "original_title": {
                        "$regex": escaped_query,
                        "$options": "i"
                    }
                }
            ]
        }).limit(20)

        return [
            self._document_to_movie(document)
            for document in documents
        ]
