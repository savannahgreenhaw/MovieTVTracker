import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.main import app
from backend.database import Base, get_db


# Create a separate temporary test database
TEST_DATABASE_URL = "sqlite://"

test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine
)


# Set up a fresh database for each test
@pytest.fixture
def client():
    Base.metadata.create_all(bind=test_engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)


# Sample movie data for testing
sample_movie = {
    "tmdb_id": 550,
    "media_type": "movie",
    "title": "Fight Club",
    "description": "A movie about an underground fight club.",
    "release_date": "1999-10-15",
    "genre": "Drama",
    "watch_status": "Want to Watch",
    "personal_rating": None,
    "platform": None,
    "review": None,
    "is_favorite": False,
    "notes": None
}


# CREATE - Test adding a movie
def test_create_entertainment(client):
    response = client.post(
        "/entertainment/",
        json=sample_movie
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] is not None
    assert data["title"] == "Fight Club"
    assert data["tmdb_id"] == 550
    assert data["media_type"] == "movie"


# READ ALL - Test retrieving every movie
def test_get_all_entertainment(client):
    client.post("/entertainment/", json=sample_movie)

    response = client.get("/entertainment/")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["title"] == "Fight Club"


# READ ONE - Test retrieving one movie by ID
def test_get_entertainment(client):
    create_response = client.post(
        "/entertainment/",
        json=sample_movie
    )

    item_id = create_response.json()["id"]

    response = client.get(f"/entertainment/{item_id}")

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == item_id
    assert data["title"] == "Fight Club"


# UPDATE - Test changing a movie's information
def test_update_entertainment(client):
    create_response = client.post(
        "/entertainment/",
        json=sample_movie
    )

    item_id = create_response.json()["id"]

    updates = {
        "watch_status": "Have Watched",
        "personal_rating": 5.0,
        "review": "Great movie!"
    }

    response = client.put(
        f"/entertainment/{item_id}",
        json=updates
    )

    assert response.status_code == 200

    data = response.json()

    assert data["watch_status"] == "Have Watched"
    assert data["personal_rating"] == 5.0
    assert data["review"] == "Great movie!"


# DELETE - Test removing a movie
def test_delete_entertainment(client):
    create_response = client.post(
        "/entertainment/",
        json=sample_movie
    )

    item_id = create_response.json()["id"]

    response = client.delete(
        f"/entertainment/{item_id}"
    )

    assert response.status_code == 200
    assert response.json()["message"] == (
        "Movie or TV show deleted successfully"
    )

    # Verify the movie was actually deleted
    get_response = client.get(
        f"/entertainment/{item_id}"
    )

    assert get_response.status_code == 404
