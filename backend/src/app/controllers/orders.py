from bson import ObjectId
from flask import Blueprint, jsonify, request

from ..auth import require_user_id
from ..services.orders import (
    create_order,
    get_order,
    get_customer_profile,
)


orders_bp = Blueprint("orders", __name__, url_prefix="/api/orders")


@orders_bp.post("")
def place_order():
    user_id = require_user_id()
    payload = request.get_json(silent=True)
    items = payload.get("items") if isinstance(payload, dict) else None

    if not isinstance(items, list) or not items:
        return jsonify(error="Select at least one book."), 400

    selections = []
    seen_ids = set()

    for item in items:
        if not isinstance(item, dict):
            return jsonify(error="Each item must be an object."), 400

        book_id = item.get("book_id")
        item_type = item.get("item_type")

        if not isinstance(book_id, str) or not ObjectId.is_valid(book_id):
            return jsonify(error="Invalid book ID."), 400
        if item_type not in ("buy", "rent"):
            return jsonify(error="Choose buy or rent for each book."), 400

        book_id = str(ObjectId(book_id))
        if book_id in seen_ids:
            return jsonify(error="Each book can appear once per order."), 400

        seen_ids.add(book_id)
        selections.append({"book_id": book_id, "item_type": item_type})

    try:
        order = create_order(user_id, selections)
    except ValueError as exc:
        return jsonify(error=str(exc)), 409

    return jsonify(order), 201


@orders_bp.get("/<int:order_id>")
def order_details(order_id):
    user_id = require_user_id()
    order = get_order(user_id, order_id)

    if order is None:
        return jsonify(error="Order not found."), 404

    return jsonify(order)

@orders_bp.get("/history")
def order_history():
    user_id = require_user_id()

    profile = get_customer_profile(user_id)

    if profile is None:
        return jsonify(error="Profile not found."), 404

    return jsonify(profile)
