import reflex as rx
import requests
from ..state import AuthState
from ..pricing import display_price, parse_max_price
from ..api.books import fetch_books


class CatalogState(AuthState):
    books: list[dict[str, str]] = []
    error: str = ""
    loaded: bool = False

    def _load(self, title="", author="", isbn="", max_price_cents=None, *, search=""):
        self.books = []
        self.error = ""
        self.loaded = False

        try:
            rows = fetch_books(
                self.token,
                title=title,
                author=author,
                isbn=isbn,
                max_price_cents=max_price_cents,
                search=search,
            )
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
                "price": display_price(row.get("price_cents")),
            }
            for row in rows
        ]
        self.loaded = True

    @rx.event
    def load_books(self):
        return self._load()

    @rx.event
    def search(self, fields: dict):
        try:
            max_price_cents = parse_max_price(fields.get("max_price", ""))
        except ValueError as exc:
            self.error = str(exc)
            return
        
        return self._load(
            title=fields.get("title", "").strip(),
            author=fields.get("author", "").strip(),
            isbn=fields.get("isbn", "").strip(),
            search=fields.get("search", "").strip(),
            max_price_cents=max_price_cents,
        )
        
    @rx.event
    def add_to_cart(self, book_id: str):
        if not self.token:
            return rx.redirect("/login")
        
        if self.role != "customer":
            return rx.redirect("/manager/dashboard")

        if book_id in self.cart_book_ids:
            return

        for book in self.books:
            if book["id"] == book_id:
                self.cart_items = [*self.cart_items, dict(book)]
                return


def book_row(book: rx.Var[dict[str, str]]) -> rx.Component:
    return rx.vstack(
        rx.link(book["title"], href="/books/" + book["id"]),
        rx.text(book["authors"]),
        rx.text(book["price"]),
        rx.button(
            "Add to cart",
            on_click=CatalogState.add_to_cart(book["id"]),
            disabled=AuthState.cart_book_ids.contains(book["id"]),
        ),
        align="start",
        spacing="1",
    )


def catalog_page() -> rx.Component:
    return rx.container(
        rx.vstack(
            rx.heading("Catalog"),
            rx.link(
                "Cart (", AuthState.cart_items.length(), ")",
                href="/cart",
            ),
            rx.button("Log out", on_click=AuthState.sign_out),
            rx.text(AuthState.auth_error),
            rx.form(
                rx.vstack(
                    rx.input(name="search", placeholder="Keyword (title or author)"),
                    rx.input(name="title", placeholder="Title"),
                    rx.input(name="author", placeholder="Author"),
                    rx.input(name="isbn", placeholder="ISBN"),
                    rx.input(name="max_price", placeholder="Max price ($)"),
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