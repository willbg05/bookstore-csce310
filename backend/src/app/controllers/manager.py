from flask import Blueprint, jsonify

from ..auth import require_manager_id

from ..services.orders import list_orders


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
    
@manager_bp.get("/orders")
def get_orders():
    require_manager_id()

    orders = list_orders()

    return jsonify(orders)