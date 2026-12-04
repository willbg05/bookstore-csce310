import requests

from ..config import FLASK_API_URL

def submit_order(token, items):
    response = requests.post(
        f"{FLASK_API_URL}/api/orders",
        headers={"Authorization": f"Bearer {token}"},
        json={"items": items},
        timeout=8,
    )
    response.raise_for_status()
    return response.json()


def fetch_order(token, order_id):
    response = requests.get(
        f"{FLASK_API_URL}/api/orders/{order_id}",
        headers={"Authorization": f"Bearer {token}"},
        timeout=8,
    )
    response.raise_for_status()
    return response.json()

def fetch_profile(token):
    response = requests.get(
        f"{FLASK_API_URL}/api/orders/history",
        headers={"Authorization": f"Bearer {token}"},
        timeout=8,
    )

    response.raise_for_status()
    return response.json()