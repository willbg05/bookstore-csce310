import reflex as rx

from ..state import AuthState


def cart_row(book: rx.Var[dict[str, str]]) -> rx.Component:
    return rx.hstack(
        rx.vstack(
            rx.text(book["title"], weight="bold"),
            rx.text(book["authors"]),
            rx.text(book["price"]),
            align="start",
        ),
        rx.button(
            "Remove",
            color_scheme="red",
            variant="soft",
            on_click=AuthState.remove_from_cart(book["id"]),
        ),
        justify="between",
        width="100%",
        class_name="page-panel",
    )


def cart_page() -> rx.Component:
    return rx.container(
        rx.vstack(
            rx.heading("Cart"),
            rx.link("Back to catalog", href="/books"),
            rx.cond(
                AuthState.cart_items.length() == 0,
                rx.text("Your cart is empty."),
                rx.vstack(
                    rx.foreach(AuthState.cart_items, cart_row),
                    rx.link(
                        "Proceed to checkout",
                        href="/checkout",
                        class_name="primary-link",
                    ),
                    rx.button("Empty cart", on_click=AuthState.empty_cart),
                    width="100%",
                ),
            ),
            align="start",
            width="100%",
        ),
        padding_y="2rem",
    )