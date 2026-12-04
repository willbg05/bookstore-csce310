import reflex as rx

from ..state import AuthState


def nav_link(label: str, href: str) -> rx.Component:
    return rx.link(
        label,
        href=href,
        class_name="nav-link",
    )


def navbar() -> rx.Component:
    return rx.box(
        rx.hstack(
            rx.link(
                "BookBag.py",
                href="/",
                class_name="nav-brand",
            ),

            rx.spacer(),

            nav_link("Home", "/"),
            nav_link("Catalog", "/books"),

            rx.cond(
                AuthState.role == "manager",

                rx.hstack(
                    nav_link("Dashboard", "/manager/dashboard"),
                    nav_link("Orders", "/manager/orders"),
                    nav_link("Inventory", "/manager/books"),
                    nav_link("Analytics", "/manager/analytics"),
                    spacing="4",
                ),

                rx.hstack(
                    rx.link(
                        "Cart (",
                        AuthState.cart_items.length(),
                        ")",
                        href="/cart",
                        class_name="nav-link",
                    ),

                    rx.cond(
                        AuthState.last_order_id != "",
                        rx.link(
                            "Last order",
                            href="/orders/" + AuthState.last_order_id,
                            class_name="nav-link",
                        ),
                    ),

                    rx.cond(
                        (AuthState.token != "")
                        & (AuthState.role == "customer"),
                        nav_link("My Account", "/accounts"),
                    ),

                    spacing="4",
                ),
            ),

            rx.cond(
                AuthState.token != "",

                rx.button(
                    "Log out",
                    on_click=AuthState.sign_out,
                ),

                rx.link(
                    "Log in",
                    href="/login",
                    class_name="primary-link",
                ),
            ),

            class_name="nav-inner",
            width="100%",
            align="center",
            spacing="5",
        ),

        class_name="bookbag-navbar",
    )