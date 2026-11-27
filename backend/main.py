from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database import Base, engine, get_db
from backend.models import Entertainment
from backend.schemas import (
    EntertainmentCreate,
    EntertainmentUpdate,
    EntertainmentResponse
)


# CREATE DATABASE TABLES
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Movie and TV Tracker API",
    description="API for managing a personal movie and TV show library.",
    version="1.0.0"
)


# CREATE - Add a movie or TV show
@app.post("/entertainment/", response_model=EntertainmentResponse)
def create_entertainment(
    item: EntertainmentCreate,
    db: Session = Depends(get_db)
):
    new_item = Entertainment(**item.model_dump())

    db.add(new_item)
    db.commit()
    db.refresh(new_item)

    return new_item


# READ - Get all movies and TV shows
@app.get("/entertainment/", response_model=list[EntertainmentResponse])
def get_all_entertainment(db: Session = Depends(get_db)):
    return db.query(Entertainment).all()


# READ - Get one movie or TV show
@app.get("/entertainment/{item_id}", response_model=EntertainmentResponse)
def get_entertainment(
    item_id: int,
    db: Session = Depends(get_db)
):
    item = db.query(Entertainment).filter(
        Entertainment.id == item_id
    ).first()

    if item is None:
        raise HTTPException(
            status_code=404,
            detail="Movie or TV show not found"
        )

    return item


# UPDATE - Modify a movie or TV show
@app.put("/entertainment/{item_id}", response_model=EntertainmentResponse)
def update_entertainment(
    item_id: int,
    updates: EntertainmentUpdate,
    db: Session = Depends(get_db)
):
    item = db.query(Entertainment).filter(
        Entertainment.id == item_id
    ).first()

    if item is None:
        raise HTTPException(
            status_code=404,
            detail="Movie or TV show not found"
        )

    update_data = updates.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(item, key, value)

    db.commit()
    db.refresh(item)

    return item


# DELETE - Remove a movie or TV show
@app.delete("/entertainment/{item_id}")
def delete_entertainment(
    item_id: int,
    db: Session = Depends(get_db)
):
    item = db.query(Entertainment).filter(
        Entertainment.id == item_id
    ).first()

    if item is None:
        raise HTTPException(
            status_code=404,
            detail="Movie or TV show not found"
        )

    db.delete(item)
    db.commit()

    return {"message": "Movie or TV show deleted successfully"}
