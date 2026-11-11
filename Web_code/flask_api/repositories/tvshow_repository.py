
from pymongo import MongoClient
from models.tvshow import TVShow
from models.movie import Genre
import re


class TVShowRepository:

    def __init__(self, mongo_uri, database_name):
        self.client = MongoClient(
            mongo_uri,
            serverSelectionTimeoutMS=5000
        )

        self.database = self.client[database_name]
        self.collection = self.database["series"]

        self.collection.create_index(
            "tmdb_id",
            unique=True
        )

    def _to_document(self, tvshow):
        return {
            "tmdb_id": tvshow.tmdb_id,
            "adult": tvshow.adult,
            "name": tvshow.name,
            "original_name": tvshow.original_name,
            "overview": tvshow.overview,
            "first_air_date": tvshow.first_air_date,
            "poster_path": tvshow.poster_path,
            "vote_average": tvshow.vote_average,
            "original_language": tvshow.original_language,
            "trailer_path": tvshow.trailer_path,
            "created_by": tvshow.created_by,
            "genres": [
                {
                    "id": genre.id,
                    "name": genre.name
                }
                for genre in tvshow.genres
            ]
        }

    def _from_document(self, document):
        """Convert a MongoDB document into a TVShow object."""

        genres = [
            Genre(
                id=genre["id"],
                name=genre["name"]
            )
            for genre in document.get("genres", [])
        ]

        return TVShow(
            id=str(document["_id"]),
            tmdb_id=document["tmdb_id"],
            adult=document.get("adult", False),
            name=document.get("name", ""),
            original_name=document.get("original_name", ""),
            overview=document.get("overview", ""),
            first_air_date=document.get("first_air_date"),
            poster_path=document.get("poster_path"),
            vote_average=document.get("vote_average"),
            original_language=document.get("original_language", ""),
            trailer_path=document.get("trailer_path"),
            created_by=document.get("created_by", []),
            genres=genres
        )

    def save_if_not_exists(self, tvshow):
        tvshow_data = self._to_document(tvshow)

        self.collection.update_one(
            {"tmdb_id": tvshow.tmdb_id},
            {"$setOnInsert": tvshow_data},
            upsert=True
        )

        document = self.collection.find_one(
            {"tmdb_id": tvshow.tmdb_id}
        )

        if document:
            tvshow.id = str(document["_id"])

        return tvshow

    def update(self, tvshow):
        tvshow_data = self._to_document(tvshow)

        self.collection.update_one(
            {"tmdb_id": tvshow.tmdb_id},
            {"$set": tvshow_data},
            upsert=True
        )

        document = self.collection.find_one(
            {"tmdb_id": tvshow.tmdb_id}
        )

        if document:
            tvshow.id = str(document["_id"])

        return tvshow

    def find_by_tmdb_id(self, tmdb_id):
        document = self.collection.find_one(
            {"tmdb_id": tmdb_id}
        )

        if document is None:
            return None

        return self._from_document(document)

    def search_by_name(self, query):
        """
        Search TV shows locally by name or original name.
        Case-insensitive search.
        """

        escaped_query = re.escape(query)

        documents = self.collection.find({
            "$or": [
                {
                    "name": {
                        "$regex": escaped_query,
                        "$options": "i"
                    }
                },
                {
                    "original_name": {
                        "$regex": escaped_query,
                        "$options": "i"
                    }
                }
            ]
        }).limit(20)

        return [
            self._from_document(document)
            for document in documents
        ]
