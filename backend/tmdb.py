import os
import requests
from dotenv import load_dotenv

load_dotenv()

TMDB_TOKEN = os.getenv("TOKEN")

TMDB_URL = "https://api.themoviedb.org/3"


def search_tmdb(query):
    headers = {
        "Authorization": f"Bearer {TMDB_TOKEN}",
        "accept": "application/json"
    }

    params = {
        "query": query,
        "include_adult": False,
        "language": "en-US",
        "page": 1
    }

    response = requests.get(
        f"{TMDB_URL}/search/multi",
        headers=headers,
        params=params,
        timeout=10
    )

    response.raise_for_status()

    results = response.json()["results"]

    # Only return movies and TV shows
    return [
        item for item in results
        if item.get("media_type") in ["movie", "tv"]
    ]


def get_tmdb_details(tmdb_id, media_type):
    headers = {
        "Authorization": f"Bearer {TMDB_TOKEN}",
        "accept": "application/json"
    }

    response = requests.get(
        f"{TMDB_URL}/{media_type}/{tmdb_id}",
        headers=headers,
        timeout=10
    )

    response.raise_for_status()

    item = response.json()

    # Get genre names
    genres = ", ".join(
        genre["name"] for genre in item.get("genres", [])
    )

    return {
        "tmdb_id": tmdb_id,
        "media_type": media_type,
        "title": item.get("title") or item.get("name"),
        "description": item.get("overview"),
        "release_date": item.get("release_date") or item.get("first_air_date"),
        "genre": genres,
        "poster_path": item.get("poster_path")
    }


def get_tmdb_full_details(tmdb_id, media_type):
    headers = {
        "Authorization": f"Bearer {TMDB_TOKEN}",
        "accept": "application/json"
    }

    response = requests.get(
        f"{TMDB_URL}/{media_type}/{tmdb_id}",
        headers=headers,
        timeout=10
    )

    response.raise_for_status()

    item = response.json()

    return {
        "description": item.get("overview"),
        "tmdb_rating": item.get("vote_average"),
        "vote_count": item.get("vote_count"),
        "release_date": item.get("release_date") or item.get("first_air_date"),
        "genres": [genre["name"] for genre in item.get("genres", [])],
        "runtime": item.get("runtime"),
        "episode_runtime": item.get("episode_run_time", []),
        "tagline": item.get("tagline"),
        "status": item.get("status")
    }
