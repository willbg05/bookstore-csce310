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

