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

    @rx.event
    def load_order(self):
        self.order_number = ""
        self.total = ""
        self.items = []
        self.order_error = ""

        if not self.token:
            return rx.redirect("/login")

        try:
            order = fetch_order(self.token, self.order_id)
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
        self.items = [
            {
                "title": item["title"],
                "type": item["item_type"],
                "price": display_price(item["unit_price_cents"]),
            }
            for item in order["items"]
        ]


def confirmation_row(item: rx.Var[dict[str, str]]) -> rx.Component:
    return rx.hstack(
        rx.text(item["title"]),
        rx.text(item["type"]),
        rx.text(item["price"]),
    )


def order_confirmation_page() -> rx.Component:
    return rx.container(
        rx.vstack(
            rx.heading("Order confirmation"),
            rx.text(OrderConfirmationState.order_error),
            rx.cond(
                OrderConfirmationState.order_number != "",
                rx.vstack(
                    rx.text("Order #", OrderConfirmationState.order_number),
                    rx.foreach(OrderConfirmationState.items, confirmation_row),
                    rx.text("Total: ", OrderConfirmationState.total),
                    align="start",
                ),
            ),
            rx.link("Back to catalog", href="/books"),
            align="start",
        ),
        padding_y="2rem",
    )