from flask import Flask, render_template, request, redirect, url_for
import requests

from backend.tmdb import (
    search_tmdb,
    get_tmdb_details,
    get_tmdb_full_details
)

app = Flask(__name__)

API_URL = "http://127.0.0.1:8000"


# HOME PAGE
@app.route("/")
def home():
    response = requests.get(f"{API_URL}/entertainment/")
    response.raise_for_status()

    entertainment = response.json()

    watchlist = [
        item for item in entertainment
        if item["watch_status"] == "Want to Watch"
    ]

    watching = [
        item for item in entertainment
        if item["watch_status"] == "Watching"
    ]

    watched = [
        item for item in entertainment
        if item["watch_status"] == "Have Watched"
    ]

    return render_template(
        "index.html",
        watchlist=watchlist,
        watching=watching,
        watched=watched
    )


# SEARCH MOVIES AND TV SHOWS
@app.route("/search")
def search():
    query = request.args.get("query", "").strip()

    results = search_tmdb(query) if query else []

    # Get saved library items
    response = requests.get(f"{API_URL}/entertainment/")
    response.raise_for_status()

    library = response.json()

    # Check which search results are already saved
    for item in results:
        saved_item = next(
            (
                saved for saved in library
                if saved["tmdb_id"] == item["id"]
                and saved["media_type"] == item["media_type"]
            ),
            None
        )

        item["library_id"] = saved_item["id"] if saved_item else None
        item["library_status"] = (
            saved_item["watch_status"] if saved_item else None
        )
        item["personal_rating"] = (
            saved_item["personal_rating"] if saved_item else None
        )

    return render_template(
        "search.html",
        results=results,
        query=query
    )


# ADD MOVIE OR SHOW TO LIBRARY
@app.route("/add", methods=["POST"])
def add_to_library():
    tmdb_id = int(request.form.get("tmdb_id"))
    media_type = request.form.get("media_type")
    watch_status = request.form.get("watch_status", "Want to Watch")
    query = request.form.get("query", "")

    # Check if item is already saved
    response = requests.get(f"{API_URL}/entertainment/")
    response.raise_for_status()

    library = response.json()

    already_added = any(
        item["tmdb_id"] == tmdb_id
        and item["media_type"] == media_type
        for item in library
    )

    # Add item only if it is not already saved
    if not already_added:
        item = get_tmdb_details(tmdb_id, media_type)
        item["watch_status"] = watch_status

        response = requests.post(
            f"{API_URL}/entertainment/",
            json=item
        )
        response.raise_for_status()

    return redirect(url_for("search", query=query))


# UPDATE WATCH STATUS
@app.route("/update-status/<int:item_id>", methods=["POST"])
def update_status(item_id):
    new_status = request.form.get("watch_status")

    response = requests.put(
        f"{API_URL}/entertainment/{item_id}",
        json={"watch_status": new_status}
    )
    response.raise_for_status()

    return redirect(url_for("home"))


# REMOVE ITEM FROM LIBRARY
@app.route("/remove/<int:item_id>", methods=["POST"])
def remove_from_library(item_id):
    response = requests.delete(
        f"{API_URL}/entertainment/{item_id}"
    )
    response.raise_for_status()

    return redirect(url_for("home"))


# REMOVE ITEM FROM SEARCH RESULTS
@app.route("/remove-search/<int:item_id>", methods=["POST"])
def remove_from_search(item_id):
    query = request.form.get("query", "")

    response = requests.delete(
        f"{API_URL}/entertainment/{item_id}"
    )
    response.raise_for_status()

    return redirect(url_for("search", query=query))


# VIEW MOVIE OR SHOW DETAILS
@app.route("/details/<int:item_id>")
def details(item_id):
    # Get saved item from backend
    response = requests.get(
        f"{API_URL}/entertainment/{item_id}"
    )
    response.raise_for_status()

    item = response.json()

    # Get additional TMDB information
    tmdb_info = get_tmdb_full_details(
        item["tmdb_id"],
        item["media_type"]
    )

    return render_template(
        "details.html",
        item=item,
        tmdb=tmdb_info
    )


# SAVE PERSONAL RATING, REVIEW, AND NOTES
@app.route("/details/<int:item_id>/update", methods=["POST"])
def update_details(item_id):
    rating = request.form.get("personal_rating")

    updates = {
        "personal_rating": float(rating) if rating else None,
        "review": request.form.get("review", ""),
        "notes": request.form.get("notes", "")
    }

    response = requests.put(
        f"{API_URL}/entertainment/{item_id}",
        json=updates
    )
    response.raise_for_status()

    return redirect(url_for("details", item_id=item_id))


# RUN FLASK APPLICATION
if __name__ == "__main__":
    app.run(debug=True, port=5000)
