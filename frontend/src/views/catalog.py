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
                "rental_price": display_price(row.get("rental_price_cents")),
                "copies_available": str(row.get("copies_available", 0)),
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
        rx.link(
            rx.heading(
                book["title"],
                size="5",
                font_family="Georgia, serif",
            ),
            href="/books/" + book["id"],
            color="#244b3d",
        ),

        rx.text(
            book["authors"],
            color="var(--bookbag-muted)",
            size="2",
        ),

        rx.cond(
            book["copies_available"] == "0",
            rx.badge("Out of stock", color_scheme="red"),
            rx.badge("In stock", color_scheme="green"),
        ),

        rx.spacer(),

        rx.heading(
            book["price"],
            size="5",
        ),

        rx.cond(
            book["rental_price"] != "Price unavailable",
            rx.text(
                "Rent for ",
                book["rental_price"],
                color="var(--bookbag-muted)",
                size="2",
            ),
        ),

        rx.cond(
            AuthState.role != "manager",

            rx.button(
                rx.cond(
                    AuthState.cart_book_ids.contains(book["id"]),
                    "In cart",
                    "Add to cart",
                ),

                on_click=CatalogState.add_to_cart(book["id"]),

                disabled=(
                    AuthState.cart_book_ids.contains(book["id"])
                    | (book["copies_available"] == "0")
                ),

                width="100%",
            ),
        ),

        class_name="book-card",
        width="100%",
        align="start",
        spacing="3",
    )

def catalog_page() -> rx.Component:
    return rx.container(
        rx.vstack(
            rx.heading(
                "Book Catalog",
                size="8",
                font_family="Georgia, serif",
            ),

            rx.form(
                rx.vstack(
                    rx.hstack(
                        rx.input(
                            name="search",
                            placeholder="Search by title or author...",
                            width="100%",
                            size="3",
                        ),

                        rx.button(
                            "Search",
                            type="submit",
                            size="3",
                        ),

                        width="100%",
                    ),

                    rx.accordion.root(
                        rx.accordion.item(
                            header="Advanced filters",

                            content=rx.grid(
                                rx.input(
                                    name="title",
                                    placeholder="Title",
                                ),

                                rx.input(
                                    name="author",
                                    placeholder="Author",
                                ),

                                rx.input(
                                    name="isbn",
                                    placeholder="ISBN",
                                ),

                                rx.input(
                                    name="max_price",
                                    placeholder="Maximum price ($)",
                                ),

                                columns=rx.breakpoints(
                                    initial="1",
                                    sm="2",
                                    lg="4",
                                ),

                                spacing="3",
                                width="100%",
                            ),
                        ),

                        width="100%",
                    ),

                    align="start",
                    width="100%",
                ),

                on_submit=CatalogState.search,
                width="100%",
                class_name="page-panel",
            ),

            rx.text(CatalogState.error, color="var(--bookbag-error)"),

            rx.cond(
                CatalogState.loaded
                & (CatalogState.books.length() == 0),

                rx.text("No books match your search."),

                rx.grid(
                    rx.foreach(
                        CatalogState.books,
                        book_row,
                    ),

                    columns=rx.breakpoints(
                        initial="1",
                        sm="2",
                        lg="3",
                    ),

                    spacing="4",
                    width="100%",
                    align="stretch",
                ),
            ),

            align="start",
            width="100%",
            spacing="5",
        ),

        size="4",
        padding_y="2rem",
    )