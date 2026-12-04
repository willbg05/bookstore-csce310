import reflex as rx

from .router import register_routes

app = rx.App(
    theme=rx.theme(
        appearance="light",
        accent_color="jade",
        gray_color="sand",
        radius="medium",
    ),

    style={
        "font_family": (
            "-apple-system, BlinkMacSystemFont, "
            "'Segoe UI', sans-serif"
        ),
    },

    stylesheets=["/styles.css"],
)
register_routes(app)