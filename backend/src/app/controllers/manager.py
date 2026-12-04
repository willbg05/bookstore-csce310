from flask import Blueprint, jsonify, request, send_file
from datetime import date

from ..auth import require_manager_id

from ..services.analytics import get_sales_report
from ..services.orders import (
    list_orders,
    get_manager_order,
    update_payment_status,
)
from ..services.books import (
    list_inventory,
    create_book,
    update_book,
)

from ..services.billing import BILLS_DIR, generate_bill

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


@manager_bp.get("/orders/<int:order_id>")
def order_details(order_id):
    require_manager_id()

    order = get_manager_order(order_id)

    if order is None:
        return jsonify(error="Order not found."), 404

    return jsonify(order)

@manager_bp.patch("/orders/<int:order_id>")
def change_payment_status(order_id):
    require_manager_id()

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify(error="Invalid request body."), 400

    status = data.get("payment_status")

    if status not in ("pending", "paid"):
        return jsonify(error="Invalid payment status."), 400

    updated = update_payment_status(order_id, status)

    if not updated:
        return jsonify(error="Order not found."), 404

    return jsonify(
        order_id=order_id,
        payment_status=status,
    )
    
@manager_bp.get("/orders/<int:order_id>/bill")
def download_bill(order_id):
    require_manager_id()

    order = get_manager_order(order_id)

    if order is None:
        return jsonify(error="Order not found."), 404

    bill_path = BILLS_DIR / f"order_{order_id}.html"

    if not bill_path.exists():
        bill_path = generate_bill(order)

    response = send_file(
        bill_path,
        mimetype="text/html",
        as_attachment=True,
        download_name=f"order_{order_id}.html",
    )

    response.headers["Cache-Control"] = "no-store"

    return response

@manager_bp.get("/books")
def get_inventory():
    require_manager_id()

    return jsonify(list_inventory())

@manager_bp.post("/books")
def add_book():
    require_manager_id()

    data = request.get_json(silent=True)

    try:
        book_id = create_book(data)

    except ValueError as exc:
        return jsonify(error=str(exc)), 400

    return jsonify(book_id=book_id), 201

@manager_bp.patch("/books/<book_id>")
def edit_book(book_id):
    require_manager_id()

    data = request.get_json(silent=True)

    try:
        book = update_book(book_id, data)

    except ValueError as exc:
        return jsonify(error=str(exc)), 400

    if book is None:
        return jsonify(error="Book not found."), 404

    return jsonify(book)

@manager_bp.get("/analytics")
def analytics():
    require_manager_id()

    try:
        start = date.fromisoformat(
            request.args.get("start", "")
        )

        end = date.fromisoformat(
            request.args.get("end", "")
        )

        if start > end or start.year < 1000 or end == date.max:
            raise ValueError()

    except ValueError:
        return jsonify(
            error="Enter a valid start and end date."
        ), 400

    return jsonify(get_sales_report(start, end))