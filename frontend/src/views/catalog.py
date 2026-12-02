import reflex as rx
import requests
from ..state import AuthState

from ..api.books import fetch_books


class CatalogState(AuthState):
    books: list[dict[str, str]] = []
    error: str = ""
    loaded: bool = False

    def _load(self, title="", author="", isbn=""):
        self.books = []
        self.error = ""
        self.loaded = False

        if not self.token:
            return rx.redirect("/login")

        try:
            rows = fetch_books(self.token, title, author, isbn)
        except requests.HTTPError as exc:
            if exc.response is not None and exc.response.status_code == 401:
                self.token = ""
                return rx.redirect("/login")
            self.error = "The catalog service could not complete your search."
            return
        except (requests.RequestException, ValueError):
            self.error = "Could not load the catalog. Please try again."
            return

        self.books = [
            {
                "id": row["_id"],
                "title": row["title"],
                "authors": row.get("authors") or "Unknown author",
            }
            for row in rows
        ]
        self.loaded = True

    @rx.event
    def load_books(self):
        return self._load()

    @rx.event
    def search(self, fields: dict):
        return self._load(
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
            rx.button("Log out", on_click=AuthState.sign_out),
            rx.text(AuthState.auth_error),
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