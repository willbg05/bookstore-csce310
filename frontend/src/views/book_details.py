import asyncio
import reflex as rx
import requests

from ..api.books import (
    fetch_book,
    fetch_reviews,
    submit_review,
)

from ..state import AuthState
from ..pricing import display_price


class BookDetailsState(AuthState):
    title: str = ""
    authors: str = ""
    isbn: str = ""
    price: str = ""
    copies_available: int = 0
    error: str = ""
    loaded: bool = False
    current_book_id: str = ""
    average_rating: str = "No ratings yet"
    reviews: list[dict[str, str]] = []
    review_error: str = ""

    @rx.event
    async def load_book(self):
        self.loaded = False
        self.error = ""
        self.reviews = []
        self.average_rating = "No ratings yet"
        self.review_error = ""
        book_id = self.router.url.path.rstrip("/").rsplit("/", 1)[-1]
        
        self.current_book_id = book_id

        try:
            book = await asyncio.to_thread(
                fetch_book,
                book_id,
            )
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
        await self._load_reviews()
        
    async def _load_reviews(self):
        self.review_error = ""

        try:
            result = await asyncio.to_thread(
                fetch_reviews,
                self.current_book_id,
            )

        except requests.RequestException:
            self.review_error = "Could not load reviews."
            return

        self.average_rating = (
            f"{result['average_rating']} / 5"
            if result["review_count"] > 0
            else "No ratings yet"
        )

        self.reviews = [
            {
                "rating": str(review["rating"]),
                "comment": review["comment"],
            }
            for review in result["reviews"]
        ]

    @rx.event
    async def write_review(self, fields: dict):
        self.review_error = ""

        if not self.token:
            return rx.redirect("/login")

        try:
            await asyncio.to_thread(
                submit_review,
                self.token,
                self.current_book_id,
                int(fields.get("rating", "5")),
                fields.get("comment", ""),
            )

        except (requests.RequestException, ValueError):
            self.review_error = "Could not save review."
            return

        await self._load_reviews()
    
def review_row(review: rx.Var[dict[str, str]]) -> rx.Component:
    return rx.vstack(
        rx.text(review["rating"] + " / 5 stars"),
        rx.text(review["comment"]),
        align="start",
    )


def reviews_section() -> rx.Component:
    return rx.vstack(
        rx.heading("Reviews", size="5"),
        rx.text(BookDetailsState.average_rating),
        rx.text(BookDetailsState.review_error, class_name="error-text"),

        rx.foreach(
            BookDetailsState.reviews,
            review_row,
        ),

        rx.cond(
            (AuthState.token != "")
            & (AuthState.role == "customer"),

            rx.form(
                rx.vstack(
                    rx.select(
                        ["1", "2", "3", "4", "5"],
                        name="rating",
                        default_value="5",
                    ),

                    rx.text_area(
                        name="comment",
                        placeholder="Write your review",
                    ),

                    rx.button(
                        "Submit review",
                        type="submit",
                    ),
                ),

                on_submit=BookDetailsState.write_review,
            ),

            rx.cond(
                AuthState.token == "",
                rx.link("Log in to write a review", href="/login"),
            ),
        ),

        align="start",
    )


def book_details_page() -> rx.Component:
    return rx.container(
        rx.vstack(
            rx.link("Back to catalog", href="/books"),
            rx.cond(
                BookDetailsState.error != "",
                rx.text(BookDetailsState.error, class_name="error-text"),
                rx.cond(
                    BookDetailsState.loaded,
                    rx.vstack(
                        rx.heading(BookDetailsState.title),
                        rx.text(BookDetailsState.authors),
                        rx.text("ISBN: ", BookDetailsState.isbn),
                        rx.text("Price: ", BookDetailsState.price),
                        rx.text("Available copies: ", BookDetailsState.copies_available),
                        rx.divider(),
                        reviews_section(),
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