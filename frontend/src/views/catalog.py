import reflex as rx
import requests

from ..api.books import fetch_books


class CatalogState(rx.State):
    books: list[dict[str, str]] = []
    error: str = ""
    loaded: bool = False

    def _load(self, title="", author="", isbn=""):
        self.error = ""
        try:
            rows = fetch_books(title, author, isbn)
            self.books = [
                {
                    "id": row["_id"],
                    "title": row["title"],
                    "authors": row.get("authors") or "Unknown author",
                }
                for row in rows
            ]
        except (requests.RequestException, ValueError):
            self.books = []
            self.error = "Could not load books. Check that Flask and MongoDB are running."

        self.loaded = True

    @rx.event
    def load_books(self):
        self._load()

    @rx.event
    def search(self, fields: dict):
        self._load(
            title=fields.get("title", "").strip(),
            author=fields.get("author", "").strip(),
            isbn=fields.get("isbn", "").strip(),
        )


def book_row(book: rx.Var[dict[str, str]]) -> rx.Component:
    return rx.vstack(
        rx.link(book["title"], href="/books/" + book["id"]),
        rx.text(book["authors"]),
        align="start",
        spacing="1",
    )


def catalog_page() -> rx.Component:
    return rx.container(
        rx.vstack(
            rx.heading("Catalog"),
            rx.form(
                rx.vstack(
                    rx.input(name="title", placeholder="Title"),
                    rx.input(name="author", placeholder="Author"),
                    rx.input(name="isbn", placeholder="ISBN"),
                    rx.button("Search", type="submit"),
                    align="start",
                ),
                on_submit=CatalogState.search,
            ),
            rx.cond(
                CatalogState.error != "",
                rx.text(CatalogState.error),
                rx.cond(
                    CatalogState.loaded & (CatalogState.books.length() == 0),
                    rx.text("No books match your search."),
                    rx.vstack(
                        rx.foreach(CatalogState.books, book_row),
                        align="start",
                        spacing="4",
                    ),
                ),
            ),
            align="start",
            spacing="5",
        ),
        padding_y="2rem",
    )