import reflex as rx

from ..state import AuthState


def login_page() -> rx.Component:
    return rx.container(
        rx.vstack(
            rx.heading("Log in"),
            rx.form(
                rx.vstack(
                    rx.input(
                        name="username",
                        placeholder="Username",
                        required=True,
                        auto_complete="username",
                    ),
                    rx.input(
                        name="password",
                        type="password",
                        placeholder="Password",
                        required=True,
                        auto_complete="current-password",
                    ),
                    rx.button("Log in", type="submit"),
                    align="start",
                ),
                on_submit=AuthState.sign_in,
            ),
            rx.text(AuthState.auth_error),
            rx.link("Create an account", href="/register"),
            rx.link("Back to home", href="/"),
            align="start",
        ),
        padding_y="2rem",
    )