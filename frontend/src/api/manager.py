import requests

from ..config import FLASK_API_URL


def verify_manager(token: str) -> dict:
    response = requests.get(
        f"{FLASK_API_URL}/api/manager/me",
        headers={
            "Authorization": f"Bearer {token}"
        },
        timeout=8,
    )

    response.raise_for_status()

    return response.json()

def fetch_orders(token: str) -> list:
    response = requests.get(
        f"{FLASK_API_URL}/api/manager/orders",
        headers={
            "Authorization": f"Bearer {token}"
        },
        timeout=8,
    )

    response.raise_for_status()

    return response.json()

def fetch_manager_order(token: str, order_id: str) -> dict:
    response = requests.get(
        f"{FLASK_API_URL}/api/manager/orders/{order_id}",
        headers={"Authorization": f"Bearer {token}"},
        timeout=8,
    )

    response.raise_for_status()

    return response.json()


def set_payment_status(token: str, order_id: str, status: str):
    response = requests.patch(
        f"{FLASK_API_URL}/api/manager/orders/{order_id}",
        headers={"Authorization": f"Bearer {token}"},
        json={"payment_status": status},
        timeout=8,
    )

    response.raise_for_status()

    return response.json()


def fetch_bill(token: str, order_id: str) -> bytes:
    response = requests.get(
        f"{FLASK_API_URL}/api/manager/orders/{order_id}/bill",
        headers={"Authorization": f"Bearer {token}"},
        timeout=8,
    )

    response.raise_for_status()

    return response.content

def fetch_inventory(token: str) -> list:
    response = requests.get(
        f"{FLASK_API_URL}/api/manager/books",
        headers={"Authorization": f"Bearer {token}"},
        timeout=8,
    )

    response.raise_for_status()

    return response.json()


def add_book(token: str, book: dict) -> dict:
    response = requests.post(
        f"{FLASK_API_URL}/api/manager/books",
        headers={"Authorization": f"Bearer {token}"},
        json=book,
        timeout=8,
    )

    response.raise_for_status()

    return response.json()


def edit_book(token: str, book_id: str, book: dict) -> dict:
    response = requests.patch(
        f"{FLASK_API_URL}/api/manager/books/{book_id}",
        headers={"Authorization": f"Bearer {token}"},
        json=book,
        timeout=8,
    )

    response.raise_for_status()

    return response.json()

def fetch_analytics(token, start, end):
    response = requests.get(
        f"{FLASK_API_URL}/api/manager/analytics",
        headers={"Authorization": f"Bearer {token}"},
        params={
            "start": start,
            "end": end,
        },
        timeout=8,
    )

    response.raise_for_status()
    return response.json()

