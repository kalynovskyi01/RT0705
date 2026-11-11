from pymongo import MongoClient

from models.movie import Movie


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
        # Convert the Movie object into a MongoDB document
        movie_data = {
            "tmdb_id": movie.tmdb_id,
            "adult": movie.adult,
            "title": movie.title,
            "original_title": movie.original_title,
            "overview": movie.overview,
            "release_date": (
                movie.release_date.isoformat()
                if movie.release_date else None
            ),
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

        # Insert the movie only if it does not already exist
        self.collection.update_one(
            {"tmdb_id": movie.tmdb_id},
            {"$setOnInsert": movie_data},
            upsert=True
        )

        # Retrieve the stored document
        document = self.collection.find_one(
            {"tmdb_id": movie.tmdb_id}
        )

        # Assign the MongoDB ID to the Movie object
        if document:
            movie.id = str(document["_id"])

        return movie