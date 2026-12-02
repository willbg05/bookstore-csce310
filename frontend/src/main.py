import reflex as rx

from .router import register_routes

app = rx.App()
register_routes(app)