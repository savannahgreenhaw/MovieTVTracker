from sqlalchemy import Column, Integer, String, Text, Float, Boolean
from backend.database import Base

class Entertainment(Base):
    __tablename__ = "entertainment"

    id = Column(Integer, primary_key=True, index=True)
    tmdb_id = Column(Integer, nullable=False)
    media_type = Column(String, nullable=False)
    title = Column(String, nullable=False)
    description = Column(Text)
    release_date = Column(String)
    genre = Column(String)
    poster_path = Column(String)
    watch_status = Column(String, default="Want to Watch")
    personal_rating = Column(Float, nullable=True)
    platform = Column(String, nullable=True)
    review = Column(Text, nullable=True)
    is_favorite = Column(Boolean, default=False)
    notes = Column(Text, nullable=True)
