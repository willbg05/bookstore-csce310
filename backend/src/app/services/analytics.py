from ..order_database import connect_orders_db


def get_sales_report(start_date, end_date):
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
                WHERE orders.created_at >= %s
                  AND orders.created_at < DATE_ADD(%s, INTERVAL 1 DAY)
                ORDER BY orders.created_at DESC, orders.id DESC
                """,
                (start_date, end_date),
            )

            orders = cursor.fetchall()

            for order in orders:
                order["created_at"] = order["created_at"].isoformat(
                    sep=" ",
                    timespec="seconds",
                )

            paid_orders = [
                order for order in orders
                if order["payment_status"] == "paid"
            ]

            cursor.execute(
                """
                SELECT
                    order_items.book_id,
                    MAX(order_items.title) AS title,
                    COUNT(*) AS units_sold
                FROM order_items
                JOIN orders
                    ON order_items.order_id = orders.id
                WHERE orders.payment_status = 'paid'
                  AND order_items.item_type = 'buy'
                  AND orders.created_at >= %s
                  AND orders.created_at < DATE_ADD(%s, INTERVAL 1 DAY)
                GROUP BY order_items.book_id
                ORDER BY
                    units_sold DESC,
                    title ASC,
                    order_items.book_id ASC
                LIMIT 10
                """,
                (start_date, end_date),
            )

            return {
                "total_orders": len(orders),
                "paid_orders": len(paid_orders),
                "revenue_cents": sum(
                    order["total_cents"]
                    for order in paid_orders
                ),
                "orders": orders,
                "best_sellers": cursor.fetchall(),
            }

    finally:
        connection.close()