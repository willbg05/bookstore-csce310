import asyncio
import reflex as rx
import requests

from ..api.orders import fetch_order
from ..pricing import display_price
from ..state import AuthState


class OrderConfirmationState(AuthState):
    order_number: str = ""
    total: str = ""
    items: list[dict[str, str]] = []
    order_error: str = ""
    payment_status: str = ""

    @rx.event
    async def load_order(self):
        self.order_number = ""
        self.total = ""
        self.items = []
        self.order_error = ""
        self.payment_status = ""

        if not self.token:
            return rx.redirect("/login")

        try:
            order = await asyncio.to_thread(
                fetch_order,
                self.token,
                self.order_id,
            )
        except requests.HTTPError as exc:
            if exc.response is not None and exc.response.status_code == 401:
                self.token = ""
                self.cart_items = []
                return rx.redirect("/login")
            self.order_error = "Could not load this order."
            return
        except requests.RequestException:
            self.order_error = "Could not reach the order service."
            return

        self.order_number = str(order["order_id"])
        self.total = display_price(order["total_cents"])
        self.payment_status = order["payment_status"]
        self.items = [
            {
                "title": item["title"],
                "type": item["item_type"],
                "price": display_price(item["unit_price_cents"]),
            }
            for item in order["items"]
        ]


def confirmation_row(item: rx.Var[dict[str, str]]) -> rx.Component:
    return rx.table.row(
        rx.table.cell(item["title"]),
        rx.table.cell(item["type"]),
        rx.table.cell(item["price"]),
    )


def order_confirmation_page() -> rx.Component:
    return rx.container(
        rx.vstack(
            rx.heading("Order confirmation", size="8"),

            rx.text(
                OrderConfirmationState.order_error,
                class_name="error-text",
            ),

            rx.cond(
                OrderConfirmationState.order_number != "",

                rx.vstack(
                    rx.flex(
                        rx.vstack(
                            rx.heading(
                                "Order #",
                                OrderConfirmationState.order_number,
                                size="6",
                            ),

                            rx.text(
                                "Your order has been recorded.",
                                class_name="muted-text",
                            ),

                            align="start",
                            spacing="1",
                        ),

                        rx.cond(
                            OrderConfirmationState.payment_status == "paid",
                            rx.badge("Paid", color_scheme="green"),
                            rx.badge(
                                "Payment pending",
                                color_scheme="amber",
                            ),
                        ),

                        justify="between",
                        align="center",
                        wrap="wrap",
                        width="100%",
                    ),

                    rx.box(
                        rx.table.root(
                            rx.table.header(
                                rx.table.row(
                                    rx.table.column_header_cell("Book"),
                                    rx.table.column_header_cell("Type"),
                                    rx.table.column_header_cell("Price"),
                                ),
                            ),

                            rx.table.body(
                                rx.foreach(
                                    OrderConfirmationState.items,
                                    confirmation_row,
                                ),
                            ),

                            width="100%",
                        ),

                        class_name="table-scroll",
                    ),

                    rx.flex(
                        rx.text("Order total", weight="medium"),
                        rx.heading(OrderConfirmationState.total, size="6"),
                        justify="between",
                        align="center",
                        width="100%",
                    ),

                    class_name="content-panel",
                    align="start",
                    width="100%",
                    spacing="5",
                ),
            ),

            rx.hstack(
                rx.link(
                    "Continue browsing",
                    href="/books",
                    class_name="primary-link",
                ),

                rx.link("Order history", href="/accounts"),

                align="center",
                class_name="action-row",
            ),

            align="start",
            width="100%",
            spacing="4",
        ),

        size="3",
        padding_y="2rem",
    )