from dataclasses import dataclass, field
from datetime import date
from typing import Optional

from models.movie import Genre


@dataclass
class TVShow:
    id: Optional[str]
    tmdb_id: int
    adult: bool
    name: str
    original_name: str
    overview: str
    first_air_date: Optional[date]
    poster_path: Optional[str]
    vote_average: Optional[float]
    original_language: str
    trailer_path: Optional[str] = None
    created_by: list[str] = field(default_factory=list)
    genres: list[Genre] = field(default_factory=list)
