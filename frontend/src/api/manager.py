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

