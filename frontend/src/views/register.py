import reflex as rx

from ..state import AuthState


def register_page() -> rx.Component:
    return rx.container(
        rx.vstack(
            rx.heading("Create an account"),

            rx.form(
                rx.vstack(
                    rx.input(
                        name="username",
                        placeholder="Username",
                        required=True,
                    ),

                    rx.input(
                        name="email",
                        placeholder="Email",
                        type="email",
                        required=True,
                    ),

                    rx.input(
                        name="password",
                        placeholder="Password",
                        type="password",
                        required=True,
                    ),

                    rx.input(
                        name="confirm_password",
                        placeholder="Confirm password",
                        type="password",
                        required=True,
                    ),

                    rx.button(
                        "Create account",
                        type="submit",
                    ),
                ),

                on_submit=AuthState.register,
            ),

            rx.text(AuthState.auth_error),
            rx.link("Already registered? Log in", href="/login"),

            align="start",
        ),
        padding_y="2rem",
    )