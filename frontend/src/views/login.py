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
                        width="100%",
                    ),
                    rx.input(
                        name="password",
                        type="password",
                        placeholder="Password",
                        required=True,
                        auto_complete="current-password",
                        width="100%",
                    ),
                    rx.button("Log in", type="submit", width="100%",),
                    align="start",
                ),
                on_submit=AuthState.sign_in,
            ),
            rx.text(AuthState.auth_error, class_name="error-text"),
            rx.link("Create an account", href="/register"),
            rx.link("Back to home", href="/"),
            align="start",
            class_name="auth-panel",
        ),
        padding_y="2rem",
    )