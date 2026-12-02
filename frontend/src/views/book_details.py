import reflex as rx
import requests

from ..api.books import fetch_book
from ..pricing import display_price


class BookDetailsState(rx.State):
    title: str = ""
    authors: str = ""
    isbn: str = ""
    price: str = ""
    copies_available: int = 0
    error: str = ""
    loaded: bool = False

    @rx.event
    def load_book(self):
        self.loaded = False
        self.error = ""
        book_id = self.router.url.path.rstrip("/").rsplit("/", 1)[-1]

        try:
            book = fetch_book(book_id)
        except (requests.RequestException, ValueError):
            self.error = "Could not load this book. Try again."
            return

        if book is None:
            self.error = "Book not found."
            return

        self.title = book["title"]
        self.authors = book.get("authors") or "Unknown author"
        self.isbn = book.get("isbn") or "Unavailable"
        self.price = display_price(book.get("price_cents"))
        self.copies_available = book["copies_available"]
        self.loaded = True


def book_details_page() -> rx.Component:
    return rx.container(
        rx.vstack(
            rx.link("Back to catalog", href="/books"),
            rx.cond(
                BookDetailsState.error != "",
                rx.text(BookDetailsState.error),
                rx.cond(
                    BookDetailsState.loaded,
                    rx.vstack(
                        rx.heading(BookDetailsState.title),
                        rx.text(BookDetailsState.authors),
                        rx.text("ISBN: ", BookDetailsState.isbn),
                        rx.text("Price: ", BookDetailsState.price),
                        rx.text("Available copies: ", BookDetailsState.copies_available),
                        align="start",
                    ),
                    rx.text("Loading book…"),
                ),
            ),
            align="start",
            spacing="4",
        ),
        padding_y="2rem",
    )