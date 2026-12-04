import asyncio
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
    async def place_order(self, fields: dict):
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
            order = await asyncio.to_thread(
                submit_order,
                self.token,
                items,
            )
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
    return rx.flex(
        rx.vstack(
            rx.heading(book["title"], size="4"),

            rx.text(
                book["authors"],
                class_name="muted-text",
            ),

            rx.text(
                "Buy: ",
                book["price"],
                weight="medium",
            ),

            rx.cond(
                book["rental_price"] != "Price unavailable",

                rx.text(
                    "Rent: ",
                    book["rental_price"],
                    class_name="muted-text",
                ),

                rx.text(
                    "Rental unavailable",
                    class_name="muted-text",
                ),
            ),

            align="start",
            spacing="1",
            flex="1",
        ),

        rx.vstack(
            rx.text(
                "Purchase option",
                weight="medium",
                size="2",
            ),

            rx.cond(
                book["rental_price"] != "Price unavailable",

                rx.select(
                    ["buy", "rent"],
                    name=book["id"],
                    default_value="buy",
                    width="100%",
                ),

                rx.select(
                    ["buy"],
                    name=book["id"],
                    default_value="buy",
                    width="100%",
                ),
            ),

            align="start",
            min_width="150px",
        ),

        align="center",
        justify="between",
        wrap="wrap",
        spacing="4",
        width="100%",
        class_name="checkout-item",
    )

def checkout_page() -> rx.Component:
    return rx.container(
        rx.vstack(
            rx.link("Back to cart", href="/cart"),

            rx.heading("Checkout", size="8"),

            rx.text(
                CheckoutState.checkout_error,
                class_name="error-text",
            ),

            rx.form(
                rx.vstack(
                    rx.heading("Review your books", size="5"),

                    rx.foreach(
                        AuthState.cart_items,
                        checkout_row,
                    ),

                    rx.text(
                        "Final prices and availability are verified "
                        "when you place your order.",
                        class_name="muted-text",
                        size="2",
                    ),

                    rx.flex(
                        rx.text(
                            AuthState.cart_items.length(),
                            " selected books",
                            weight="medium",
                        ),

                        rx.button(
                            "Place order",
                            type="submit",
                            size="3",
                            disabled=AuthState.cart_items.length() == 0,
                        ),

                        align="center",
                        justify="between",
                        wrap="wrap",
                        spacing="3",
                        width="100%",
                    ),

                    align="start",
                    width="100%",
                    spacing="4",
                ),

                on_submit=CheckoutState.place_order,
                class_name="content-panel",
                width="100%",
            ),

            align="start",
            width="100%",
            spacing="4",
        ),

        size="3",
        padding_y="2rem",
    )