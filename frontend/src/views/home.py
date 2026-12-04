import reflex as rx
import asyncio
import requests

from ..api.books import fetch_top_rated_books
from ..pricing import display_price


class HomeState(rx.State):
    top_books: list[dict[str, str]] = []
    top_books_error: str = ""
    top_books_loaded: bool = False

    @rx.event
    async def load_top_books(self):
        self.top_books = []
        self.top_books_error = ""
        self.top_books_loaded = False

        try:
            books = await asyncio.to_thread(
                fetch_top_rated_books
            )

        except requests.RequestException:
            self.top_books_error = (
                "Could not load highest-rated books."
            )
            return

        self.top_books = [
            {
                "id": book["_id"],
                "title": book["title"],
                "authors": book["authors"],
                "price": display_price(
                    book["price_cents"]
                ),
                "rating": (
                    f"{book['average_rating']:.1f}"
                ),
                "review_count": str(
                    book["review_count"]
                ),
            }
            for book in books
        ]

        self.top_books_loaded = True
        
def top_rated_card(
    book: rx.Var[dict[str, str]]
) -> rx.Component:

    return rx.vstack(
        rx.hstack(
            rx.icon(
                "star",
                size=18,
                color="#a26b12",
                fill="#a26b12",
            ),

            rx.text(
                book["rating"],
                " / 5",
                weight="medium",
                color="#734a0c",
            ),

            spacing="2",
        ),

        rx.link(
            rx.heading(
                book["title"],
                size="5",
                font_family="Georgia, serif",
            ),

            href="/books/" + book["id"],
        ),

        rx.text(
            book["authors"],
            class_name="muted-text",
            size="2",
        ),

        rx.text(
            book["review_count"],
            " reviews",
            class_name="muted-text",
            size="2",
        ),

        rx.spacer(),

        rx.heading(
            book["price"],
            size="5",
        ),

        rx.link(
            "View book",
            href="/books/" + book["id"],
            class_name="primary-link",
        ),

        class_name="top-rated-card",
        align="start",
        spacing="3",
    )
    
def top_rated_section() -> rx.Component:
    return rx.vstack(
        rx.flex(
            rx.heading(
                "Highest Rated Books",
                size="7",
                font_family="Georgia, serif",
                color="var(--bookbag-primary)",
            ),

            rx.link(
                "View catalog →",
                href="/books",
            ),

            justify="between",
            align="center",
            width="100%",
            wrap="wrap",
        ),

        rx.text(
            "Discover favorites from the BookBag community.",
            class_name="muted-text",
        ),

        rx.cond(
            HomeState.top_books_error != "",

            rx.text(
                HomeState.top_books_error,
                class_name="error-text",
            ),

            rx.cond(
                HomeState.top_books_loaded,

                rx.cond(
                    HomeState.top_books.length() == 0,

                    rx.text(
                        "No books have been rated yet.",
                        class_name="muted-text",
                    ),

                    rx.box(
                        rx.foreach(
                            HomeState.top_books,
                            top_rated_card,
                        ),

                        class_name="top-rated-strip",
                        tab_index=0,
                    ),
                ),

                rx.text(
                    "Loading books...",
                    class_name="muted-text",
                ),
            ),
        ),

        width="100%",
        align="start",
        spacing="4",
        padding_bottom="2rem",
    )
    
def home_page() -> rx.Component:
    return rx.container(
        rx.vstack(
            rx.heading(
                "Find your next great read.",
                font_family="Georgia, serif",
                font_size=["36px", "48px", "64px"],
                color="#244b3d",
                max_width="750px",
                line_height="1.15",
            ),

            rx.text(
                "Explore the catalog, discover new books, "
                "and purchase or rent your favorites.",
                font_size="18px",
                color="var(--bookbag-muted)",
                max_width="560px",
            ),

            rx.link(
                "Browse books",
                href="/books",
                class_name="primary-link",
            ),

            align="start",
            spacing="6",
            padding_y="100px",
        ),

        rx.divider(),

        rx.box(
            top_rated_section(),
            padding_top="2rem",
            width="100%",
        ),

        size="4",
    )