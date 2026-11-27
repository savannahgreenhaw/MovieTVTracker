from pydantic import BaseModel, ConfigDict
from typing import Optional


class EntertainmentCreate(BaseModel):
    tmdb_id: int
    media_type: str
    title: str
    description: Optional[str] = None
    release_date: Optional[str] = None
    genre: Optional[str] = None
    poster_path: Optional[str] = None
    watch_status: str = "Want to Watch"
    personal_rating: Optional[float] = None
    platform: Optional[str] = None
    review: Optional[str] = None
    notes: Optional[str] = None
    is_favorite: bool = False


class EntertainmentUpdate(BaseModel):
    watch_status: Optional[str] = None
    personal_rating: Optional[float] = None
    platform: Optional[str] = None
    review: Optional[str] = None
    notes: Optional[str] = None
    is_favorite: Optional[bool] = None


class EntertainmentResponse(EntertainmentCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)
