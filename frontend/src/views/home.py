import reflex as rx


def home_page():
    return rx.vstack(
        rx.heading("BookBag.py"),
        rx.link("Browse books", href="/books"),
    )