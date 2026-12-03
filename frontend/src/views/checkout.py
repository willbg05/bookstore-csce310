import reflex as rx
import requests

from ..api.orders import submit_order
from ..state import AuthState


class CheckoutState(AuthState):
    checkout_error: str = ""

    @rx.event
    def load_checkout(self):
        self.checkout_error = ""
        if not self.token:
            return rx.redirect("/login")
        if not self.cart_items:
            return rx.redirect("/cart")

    @rx.event
    def place_order(self, fields: dict):
        self.checkout_error = ""

        if not self.token:
            return rx.redirect("/login")
        if not self.cart_items:
            return rx.redirect("/cart")

        items = [
            {
                "book_id": book["id"],
                "item_type": fields.get(book["id"], "buy"),
            }
            for book in self.cart_items
        ]

        try:
            order = submit_order(self.token, items)
        except requests.HTTPError as exc:
            response = exc.response

            if response is not None and response.status_code == 401:
                self.token = ""
                self.cart_items = []
                return rx.redirect("/login")

            if response is not None and response.status_code in (400, 409):
                self.checkout_error = response.json()["error"]
            else:
                self.checkout_error = "Could not confirm the order."
            return
        except requests.RequestException:
            self.checkout_error = (
                "Could not confirm whether the order was placed."
            )
            return

        self.last_order_id = str(order["order_id"])
        self.cart_items = []

        return rx.redirect(f"/orders/{self.last_order_id}")


def checkout_row(book: rx.Var[dict[str, str]]) -> rx.Component:
    return rx.hstack(
        rx.text(book["title"]),
        rx.select(
            ["buy", "rent"],
            name=book["id"],
            default_value="buy",
        ),
        justify="between",
        width="100%",
    )


def checkout_page() -> rx.Component:
    return rx.container(
        rx.vstack(
            rx.heading("Checkout"),
            rx.link("Back to cart", href="/cart"),
            rx.text(CheckoutState.checkout_error),
            rx.form(
                rx.vstack(
                    rx.foreach(AuthState.cart_items, checkout_row),
                    rx.button("Place order", type="submit"),
                    align="start",
                ),
                on_submit=CheckoutState.place_order,
            ),
            align="start",
        ),
        padding_y="2rem",
    )