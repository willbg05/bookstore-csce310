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
                        width="100%",
                    ),

                    rx.input(
                        name="email",
                        placeholder="Email",
                        type="email",
                        required=True,
                        width="100%",
                    ),

                    rx.input(
                        name="password",
                        placeholder="Password",
                        type="password",
                        required=True,
                        width="100%",
                    ),

                    rx.input(
                        name="confirm_password",
                        placeholder="Confirm password",
                        type="password",
                        required=True,
                        width="100%",
                    ),

                    rx.button(
                        "Create account",
                        type="submit",
                        width="100%",
                    ),
                ),

                on_submit=AuthState.register,
            ),

            rx.text(AuthState.auth_error, class_name="error-text"),
            rx.link("Already registered? Log in", href="/login"),

            align="start",
            class_name="auth-panel",
        ),
        padding_y="2rem",
    )