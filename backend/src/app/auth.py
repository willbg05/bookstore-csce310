import os

import requests
from flask import abort, request


def require_user_id() -> int:
    authorization = request.headers.get("Authorization", "")
    scheme, _, token = authorization.partition(" ")

    if scheme.lower() != "bearer" or not token.strip():
        abort(401, description="Login required")

    auth_url = os.environ.get("AUTH_SERVICE_URL", "http://127.0.0.1:8081")

    try:
        response = requests.get(
            f"{auth_url.rstrip('/')}/auth/session",
            headers={"Authorization": authorization},
            timeout=2,
            allow_redirects=False,
        )
    except requests.RequestException:
        abort(503, description="Authentication service unavailable")

    if response.status_code == 401:
        abort(401, description="Invalid session")

    if response.status_code != 200:
        abort(502, description="Authentication service returned an error")

    try:
        user_id = response.json()["user_id"]
    except (ValueError, KeyError, TypeError):
        abort(502, description="Invalid response from authentication service")

    if type(user_id) is not int:
        abort(502, description="Invalid user ID from authentication service")

    return user_id