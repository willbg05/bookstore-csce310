import os

import requests
from flask import abort, request


def require_session() -> dict:
    authorization = request.headers.get("Authorization", "")
    scheme, _, token = authorization.partition(" ")

    if scheme.lower() != "bearer" or not token.strip():
        abort(401, description="Login required")

    auth_url = os.environ.get("AUTH_URL", "http://127.0.0.1:8081")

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
        session = response.json()
        user_id = session["user_id"]
        role = session["role"]
    except (ValueError, KeyError, TypeError):
        abort(502, description="Invalid authentication response")

    if type(user_id) is not int:
        abort(502, description="Invalid user ID")

    if role not in ("customer", "manager"):
        abort(502, description="Invalid user role")

    return session

def require_user_id() -> int:
    session = require_session()

    if session["role"] != "customer":
        abort(403, description="Customer access required")

    return session["user_id"]


def require_manager_id() -> int:
    session = require_session()

    if session["role"] != "manager":
        abort(403, description="Manager access required")

    return session["user_id"]