from datetime import date
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Genre:
    id: int
    name: str


@dataclass
class Movie:
    id: Optional[str]
    tmdb_id: int
    adult: bool
    title: str
    original_title: str
    overview: str
    release_date: Optional[str]
    poster_path: Optional[str]
    vote_average: Optional[float] 
    original_language: str
    trailer_path: Optional[str] = None
    directed_by: Optional[str] = None
    genres: list[Genre] = field(default_factory=list)