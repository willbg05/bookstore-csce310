import os
from bson import ObjectId
from flask import current_app

from pymongo import ReturnDocument

from ..book_database import client, books_collection
from ..order_database import connect_orders_db

from .billing import generate_bill, queue_bill_email


def reserve_books(selections):
    def reserve(session):
        lines = []

        for selection in selections:
            book_id = selection["book_id"]
            item_type = selection["item_type"]

            book = books_collection.find_one_and_update(
                {
                    "_id": ObjectId(book_id),
                    "copies_available": {"$gte": 1},
                },
                {
                    "$inc": {"copies_available": -1},
                },
                return_document=ReturnDocument.BEFORE,
                session=session,
            )

            if book is None:
                raise ValueError(
                    "A selected book is no longer available."
                )

            price_field = (
                "price_cents"
                if item_type == "buy"
                else "rental_price_cents"
            )

            price = book.get(price_field)

            if (
                isinstance(price, bool)
                or not isinstance(price, int)
                or price < 0
            ):
                raise ValueError(
                    f"{book['title']} has no valid {item_type} price."
                )

            lines.append(
                (book_id, book["title"], item_type, price)
            )

        return lines

    with client.start_session() as session:
        return session.with_transaction(reserve)
    
def restore_books(lines):
    def restore(session):
        for line in lines:
            book_id = line[0]

            result = books_collection.update_one(
                {"_id": ObjectId(book_id)},
                {"$inc": {"copies_available": 1}},
                session=session,
            )

            if result.matched_count == 0:
                raise RuntimeError(
                    f"Could not restore book {book_id}."
                )

    with client.start_session() as session:
        session.with_transaction(restore)

def create_order(user_id, selections):
    connection = connect_orders_db()

    lines = None
    order_id = None
    commit_started = False

    try:
        # Reserve the selected books in MongoDB.
        lines = reserve_books(selections)

        total_cents = sum(line[3] for line in lines)

        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO orders (user_id, total_cents)
                VALUES (%s, %s)
                """,
                (user_id, total_cents),
            )

            order_id = cursor.lastrowid

            cursor.executemany(
                """
                INSERT INTO order_items
                    (
                        order_id,
                        book_id,
                        title,
                        item_type,
                        unit_price_cents
                    )
                VALUES (%s, %s, %s, %s, %s)
                """,
                [(order_id, *line) for line in lines],
            )

        commit_started = True
        connection.commit()

    except Exception:
        try:
            connection.rollback()
        except Exception:
            current_app.logger.exception(
                "MySQL rollback failed."
            )

        if lines is not None and not commit_started:
            try:
                restore_books(lines)
            except Exception:
                current_app.logger.exception(
                    "Could not restore reserved inventory: %s",
                    [line[0] for line in lines],
                )

        elif lines is not None:
            current_app.logger.error(
                "Uncertain MySQL commit for order %s. "
                "Check order and inventory records.",
                order_id,
            )

        raise

    finally:
        connection.close()
        
    order = {
        "order_id": order_id,
        "total_cents": total_cents,
        "items": [
            {
                "book_id": line[0],
                "title": line[1],
                "item_type": line[2],
                "unit_price_cents": line[3],
            }
            for line in lines
        ],
    }

    bill_saved = True

    try:
        bill_path = generate_bill(order)

    except Exception:
        bill_saved = False

        current_app.logger.exception(
            "Could not generate bill for order %s",
            order_id,
        )

    bill_email_queued = False

    if bill_saved and os.getenv("SMTP_HOST"):
        try:
            email = get_customer_email(user_id)

            if email:
                queue_bill_email(
                    email,
                    bill_path,
                    order_id,
                )

                bill_email_queued = True

        except Exception:
            current_app.logger.exception(
                "Could not queue bill email for order %s",
                order_id,
            )

    return {
        "order_id": order_id,
        "total_cents": total_cents,
        "bill_saved": bill_saved,
        "bill_email_queued": bill_email_queued,
    }


def get_order(user_id, order_id):
    connection = connect_orders_db()
    try:
        with connection.cursor(dictionary=True) as cursor:
            cursor.execute(
                """
                SELECT id AS order_id, total_cents, payment_status
                FROM orders
                WHERE id = %s AND user_id = %s
                """,
                (order_id, user_id),
            )
            order = cursor.fetchone()
            if order is None:
                return None

            cursor.execute(
                """
                SELECT book_id, title, item_type, unit_price_cents
                FROM order_items
                WHERE order_id = %s
                ORDER BY title, book_id
                """,
                (order_id,),
            )
            order["items"] = cursor.fetchall()
            return order
    finally:
        connection.close()
        
def list_orders():
    connection = connect_orders_db()

    try:
        with connection.cursor(dictionary=True) as cursor:
            cursor.execute(
                """
                SELECT
                    orders.id AS order_id,
                    orders.user_id,
                    users.username,
                    orders.created_at,
                    orders.total_cents,
                    orders.payment_status
                FROM orders
                JOIN users ON orders.user_id = users.id
                ORDER BY orders.created_at DESC, orders.id DESC
                """
            )

            orders = cursor.fetchall()

            for order in orders:
                order["created_at"] = order["created_at"].isoformat(
                    sep=" ",
                    timespec="seconds",
                )

            return orders

    finally:
        connection.close()
        

def get_manager_order(order_id):
    connection = connect_orders_db()

    try:
        with connection.cursor(dictionary=True) as cursor:
            cursor.execute(
                """
                SELECT
                    orders.id AS order_id,
                    users.username,
                    orders.created_at,
                    orders.total_cents,
                    orders.payment_status
                FROM orders
                JOIN users ON orders.user_id = users.id
                WHERE orders.id = %s
                """,
                (order_id,),
            )

            order = cursor.fetchone()

            if order is None:
                return None

            order["created_at"] = order["created_at"].isoformat(
                sep=" ",
                timespec="seconds",
            )

            cursor.execute(
                """
                SELECT
                    book_id,
                    title,
                    item_type,
                    unit_price_cents
                FROM order_items
                WHERE order_id = %s
                ORDER BY title, book_id
                """,
                (order_id,),
            )

            order["items"] = cursor.fetchall()

            return order

    finally:
        connection.close()
        

def update_payment_status(order_id, payment_status):
    connection = connect_orders_db()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT id FROM orders WHERE id = %s FOR UPDATE",
                (order_id,),
            )

            if cursor.fetchone() is None:
                connection.rollback()
                return False

            cursor.execute(
                """
                UPDATE orders
                SET payment_status = %s
                WHERE id = %s
                """,
                (payment_status, order_id),
            )

        connection.commit()
        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
        
def get_customer_profile(user_id):
    connection = connect_orders_db()

    try:
        with connection.cursor(dictionary=True) as cursor:
            cursor.execute(
                """
                SELECT id AS user_id, username, email
                FROM users
                WHERE id = %s
                """,
                (user_id,),
            )

            profile = cursor.fetchone()

            if profile is None:
                return None

            cursor.execute(
                """
                SELECT
                    id AS order_id,
                    created_at,
                    total_cents,
                    payment_status
                FROM orders
                WHERE user_id = %s
                ORDER BY created_at DESC, id DESC
                """,
                (user_id,),
            )

            orders = cursor.fetchall()

            for order in orders:
                order["created_at"] = order["created_at"].isoformat(
                    sep=" ",
                    timespec="seconds",
                )

            profile["orders"] = orders

            return profile

    finally:
        connection.close()
        
def get_customer_email(user_id):
    connection = connect_orders_db()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT email FROM users WHERE id = %s",
                (user_id,),
            )

            result = cursor.fetchone()

            return result[0] if result else None

    finally:
        connection.close()