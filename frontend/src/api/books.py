import requests

from ..config import FLASK_API_URL


def fetch_books(token: str, title="", author="", isbn="", max_price_cents=None, *, search=""):
    params = {
        "title": title,
        "author": author,
        "isbn": isbn,
    }
    
    if search:
        params["search"] = search

    if max_price_cents is not None:
        params["max_price_cents"] = max_price_cents

    response = requests.get(
        f"{FLASK_API_URL}/api/books",
        headers={"Authorization": f"Bearer {token}"},
        params=params,
        timeout=8,
    )
    response.raise_for_status()
    return response.json()


def fetch_book(book_id):
    response = requests.get(
        f"{FLASK_API_URL}/api/books/{book_id}",
        timeout=8,
    )
    if response.status_code == 404:
        return None

    response.raise_for_status()
    return response.json()

def fetch_reviews(book_id):
    response = requests.get(
        f"{FLASK_API_URL}/api/books/{book_id}/reviews",
        timeout=8,
    )

    response.raise_for_status()
    return response.json()


def submit_review(token, book_id, rating, comment):
    response = requests.post(
        f"{FLASK_API_URL}/api/books/{book_id}/reviews",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "rating": rating,
            "comment": comment,
        },
        timeout=8,
    )

    response.raise_for_status()
    return response.json()

def fetch_top_rated_books():
    response = requests.get(
        f"{FLASK_API_URL}/api/books/top-rated",
        timeout=8,
    )

    response.raise_for_status()

    return response.json()