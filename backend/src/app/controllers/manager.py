from flask import Blueprint, jsonify

from ..auth import require_manager_id


manager_bp = Blueprint(
    "manager",
    __name__,
    url_prefix="/api/manager",
)


@manager_bp.get("/me")
def current_manager():
    manager_id = require_manager_id()

    return jsonify(
        user_id=manager_id,
        role="manager",
    )