import reflex as rx

from ..state import AuthState


def navbar() -> rx.Component:
    return rx.box(
        rx.hstack(
            # Store logo and home link
            rx.link(
                rx.heading("BookBag.py", size="5"),
                href="/",
            ),

            rx.spacer(),

            # Public navigation
            rx.link("Home", href="/"),
            rx.link("Catalog", href="/books"),

            # Manager or customer navigation
            rx.cond(
                AuthState.role == "manager",

                rx.hstack(
                    rx.link(
                        "Dashboard",
                        href="/manager/dashboard",
                    ),
                    rx.link(
                        "Orders",
                        href="/manager/orders",
                    ),
                    rx.link(
                        "Inventory",
                        href="/manager/books",
                    ),
                ),

                rx.hstack(
                    rx.link(
                        "Cart (",
                        AuthState.cart_items.length(),
                        ")",
                        href="/cart",
                    ),

                    rx.cond(
                        AuthState.last_order_id != "",
                        rx.link(
                            "Last order",
                            href="/orders/" + AuthState.last_order_id,
                        ),
                    ),
                    
                    rx.cond(
                        (AuthState.token != "")
                        & (AuthState.role == "customer"),

                        rx.link(
                            "My Account",
                            href="/accounts",
                        ),
                    ),
                ),
            ),

            # Authentication navigation
            rx.cond(
                AuthState.token != "",
                rx.button(
                    "Log out",
                    on_click=AuthState.sign_out,
                ),
                rx.link("Log in", href="/login"),
            ),

            align="center",
            spacing="5",
            width="100%",
        ),

        width="100%",
        padding="1rem",
        border_bottom="1px solid #d1d5db",
    )