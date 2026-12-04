import asyncio
import reflex as rx
import requests

from ...state import AuthState
from ...api.manager import fetch_orders
from ...pricing import display_price


class ManagerOrdersState(AuthState):
    orders_error: str = ""
    orders_loaded: bool = False

    @rx.event
    async def load_orders(self):
        self.manager_orders = []
        self.orders_error = ""
        self.orders_loaded = False

        if not self.token:
            return rx.redirect("/login")

        try:
            orders = await asyncio.to_thread(
                fetch_orders,
                self.token,
            )

        except requests.HTTPError as exc:
            status = exc.response.status_code

            if status == 401:
                self.token = ""
                self.role = ""
                self.cart_items = []
                self.last_order_id = ""
                return rx.redirect("/login")

            if status == 403:
                self.role = "customer"
                return rx.redirect("/books")

            self.orders_error = "Could not retrieve orders."
            return

        except requests.RequestException:
            self.orders_error = "Could not reach the order service."
            return

        self.role = "manager"

        self.manager_orders = [
            {
                "order_id": str(order["order_id"]),
                "username": order["username"],
                "created_at": order["created_at"],
                "total": display_price(order["total_cents"]),
                "payment_status": order["payment_status"],
            }
            for order in orders
        ]

        self.orders_loaded = True
        
def order_row(order: rx.Var[dict[str, str]]) -> rx.Component:
    return rx.table.row(
        rx.table.cell(
            rx.link(
                order["order_id"],
                href="/manager/orders/" + order["order_id"],
            ),
        ),
        rx.table.cell(order["username"]),
        rx.table.cell(order["created_at"]),
        rx.table.cell(order["total"]),
        rx.table.cell(
            rx.cond(
                order["payment_status"] == "paid",
                rx.badge("Paid", color_scheme="green"),
                rx.badge("Pending", color_scheme="amber"),
            ),
        ),
    )
    
def manager_orders_page() -> rx.Component:
    return rx.container(
        rx.vstack(
            rx.flex(
                rx.heading("Order Management", size="8"),

                rx.button(
                    "Refresh orders",
                    variant="soft",
                    on_click=ManagerOrdersState.load_orders,
                ),

                width="100%",
                justify="between",
                align="center",
                wrap="wrap",
                spacing="3",
            ),

            rx.text(
                ManagerOrdersState.orders_error,
                class_name="error-text",
            ),

            rx.cond(
                ManagerOrdersState.orders_loaded
                & (AuthState.role == "manager"),

                rx.vstack(
                    rx.text(
                        "Orders: ",
                        AuthState.manager_orders.length(),
                        class_name="muted-text",
                    ),

                    rx.cond(
                        AuthState.manager_orders.length() == 0,

                        rx.text("No orders found."),

                        rx.box(
                            rx.table.root(
                                rx.table.header(
                                    rx.table.row(
                                        rx.table.column_header_cell("Order ID"),
                                        rx.table.column_header_cell("Customer"),
                                        rx.table.column_header_cell("Date"),
                                        rx.table.column_header_cell("Total"),
                                        rx.table.column_header_cell("Payment Status"),
                                    ),
                                ),

                                rx.table.body(
                                    rx.foreach(
                                        AuthState.manager_orders,
                                        order_row,
                                    ),
                                ),

                                width="100%",
                                min_width="620px",
                            ),

                            class_name="table-scroll",
                        ),
                    ),

                    class_name="content-panel",
                    width="100%",
                    align="start",
                    spacing="3",
                ),
            ),

            align="start",
            width="100%",
            spacing="4",
        ),

        size="4",
        padding_y="2rem",
    )