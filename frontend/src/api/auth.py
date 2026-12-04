import requests

from ..config import AUTH_SERVICE_URL


def login(username: str, password: str) -> dict:
    response = requests.post(
        f"{AUTH_SERVICE_URL}/auth/login",
        json={
            "username": username,
            "password": password,
        },
        timeout=8,
    )
    response.raise_for_status()
    return response.json()

def register(username, password, email):
    response = requests.post(
        f"{AUTH_SERVICE_URL}/auth/register",
        json={
            "username": username,
            "password": password,
            "email": email,
        },
        timeout=8,
    )

    response.raise_for_status()

    return response.json()


def logout(token: str) -> None:
    response = requests.post(
        f"{AUTH_SERVICE_URL}/auth/logout",
        headers={"Authorization": f"Bearer {token}"},
        timeout=8,
    )
    response.raise_for_status()