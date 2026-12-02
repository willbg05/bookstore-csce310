import requests

from ..config import AUTH_SERVICE_URL


def login(username: str, password: str) -> str:
    response = requests.post(
        f"{AUTH_SERVICE_URL}/auth/login",
        json={"username": username, "password": password},
        timeout=8,
    )
    response.raise_for_status()
    return response.json()["token"]


def logout(token: str) -> None:
    response = requests.post(
        f"{AUTH_SERVICE_URL}/auth/logout",
        headers={"Authorization": f"Bearer {token}"},
        timeout=8,
    )
    response.raise_for_status()