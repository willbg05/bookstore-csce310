import asyncio
import reflex as rx
import requests

from ...state import AuthState
from ...pricing import display_price, parse_max_price
from ...api.manager import (
    fetch_inventory,
    add_book,
    edit_book,
)


EMPTY_FORM = {
    "title": "",
    "authors": "",
    "isbn": "",
    "price": "",
    "rental_price": "",
    "copies_available": "",
}


class InventoryState(AuthState):
    inventory: list[dict[str, str]] = []
    form: dict[str, str] = EMPTY_FORM.copy()

    editing_book_id: str = ""
    inventory_error: str = ""
    message: str = ""
    loaded: bool = False
    
    def _handle_error(self, exc):
        status = (
            exc.response.status_code
            if exc.response is not None
            else None
        )

        if status in (401, 403):
            self.inventory = []
            self.form = EMPTY_FORM.copy()
            self.editing_book_id = ""
            self.loaded = False
            self.manager_orders = []
            self.manager_order = {}
            self.manager_order_items = []

            if status == 401:
                self.token = ""
                self.role = ""
                self.cart_items = []
                self.last_order_id = ""
                return rx.redirect("/login")

            self.role = "customer"
            return rx.redirect("/books")

        if status == 400:
            try:
                self.inventory_error = exc.response.json()["error"]
            except (ValueError, KeyError):
                self.inventory_error = "Invalid book information."
        else:
            self.inventory_error = "Inventory request failed."
            
    async def _load_inventory(self):
        self.inventory = []
        self.inventory_error = ""
        self.loaded = False

        if not self.token:
            return rx.redirect("/login")

        try:
            books = await asyncio.to_thread(
                fetch_inventory,
                self.token,
            )

        except requests.HTTPError as exc:
            return self._handle_error(exc)

        except requests.RequestException:
            self.inventory_error = "Could not retrieve inventory."
            return

        self.role = "manager"

        self.inventory = [
            {
                "id": book["_id"],
                "title": book["title"],
                "authors": book.get("authors", ""),
                "isbn": book.get("isbn", ""),

                "price": (
                    display_price(book["price_cents"])[1:]
                    if book.get("price_cents") is not None
                    else ""
                ),

                "rental_price": (
                    display_price(book["rental_price_cents"])[1:]
                    if book.get("rental_price_cents") is not None
                    else ""
                ),

                "copies_available": str(
                    book.get("copies_available", 0)
                ),
            }
            for book in books
        ]

        self.loaded = True

    @rx.event
    async def load_inventory(self):
        self.form = EMPTY_FORM.copy()
        self.editing_book_id = ""
        self.message = ""

        return await self._load_inventory()
        
    @rx.event
    def select_book(self, book_id: str):
        self.inventory_error = ""
        self.message = ""

        for book in self.inventory:
            if book["id"] == book_id:
                self.editing_book_id = book_id
                self.form = {
                    field: book[field]
                    for field in EMPTY_FORM
                }
                return
            
    @rx.event
    def new_book(self):
        self.editing_book_id = ""
        self.form = EMPTY_FORM.copy()
        self.inventory_error = ""
        self.message = ""
        
    @rx.event
    def set_field(self, field: str, value: str):
        if field in EMPTY_FORM:
            self.form[field] = value
            
    @rx.event
    async def save_book(self, fields: dict):
        self.inventory_error = ""
        self.message = ""

        if not self.token:
            return rx.redirect("/login")

        try:
            price_cents = parse_max_price(fields.get("price", ""))

            rental_price_cents = parse_max_price(
                fields.get("rental_price", "")
            )

            if price_cents is None:
                raise ValueError("Purchase price is required.")

            copies = fields.get("copies_available", "").strip()

            if not copies.isascii() or not copies.isdigit():
                raise ValueError(
                    "Available copies must be a nonnegative integer."
                )

            book = {
                "title": fields["title"],
                "authors": fields["authors"],
                "isbn": fields["isbn"],
                "price_cents": price_cents,
                "rental_price_cents": rental_price_cents,
                "copies_available": int(copies),
            }

        except ValueError as exc:
            self.inventory_error = str(exc)
            return

        try:
            if self.editing_book_id:
                original = next(
                    item for item in self.inventory
                    if item["id"] == self.editing_book_id
                )

                if book["copies_available"] == int(original["copies_available"]):
                    book.pop("copies_available")
                else:
                    book["expected_copies_available"] = int(
                        original["copies_available"]
                    )

                await asyncio.to_thread(
                    edit_book,
                    self.token,
                    self.editing_book_id,
                    book,
                )

                self.message = "Book updated successfully."

            else:
                await asyncio.to_thread(
                    add_book,
                    self.token,
                    book,
                )

                self.message = "Book added successfully."

        except requests.HTTPError as exc:
            return self._handle_error(exc)

        except requests.RequestException:
            self.inventory_error = "Could not save book."
            return

        self.form = EMPTY_FORM.copy()
        self.editing_book_id = ""

        return await self._load_inventory()
        

def inventory_input(label: str, field: str) -> rx.Component:
    return rx.vstack(
        rx.text(label),

        rx.input(
            name=field,
            value=InventoryState.form[field],
            on_change=lambda value: InventoryState.set_field(
                field,
                value,
            ),
            width="100%",
        ),

        align="start",
        width="100%",
    )
    
def book_form() -> rx.Component:
    return rx.vstack(
        rx.cond(
            InventoryState.editing_book_id != "",
            rx.heading("Edit book", size="5"),
            rx.heading("Add new book", size="5"),
        ),

        rx.form(
            rx.vstack(
                rx.grid(
                    inventory_input("Title", "title"),
                    inventory_input("Author(s)", "authors"),
                    inventory_input("ISBN", "isbn"),

                    inventory_input(
                        "Purchase price ($)",
                        "price",
                    ),

                    inventory_input(
                        "Rental price ($), optional",
                        "rental_price",
                    ),

                    inventory_input(
                        "Available copies",
                        "copies_available",
                    ),

                    columns=rx.breakpoints(
                        initial="1",
                        sm="2",
                        md="3",
                    ),

                    spacing="4",
                    width="100%",
                ),

                rx.flex(
                    rx.button(
                        "Save book",
                        type="submit",
                    ),

                    rx.button(
                        "Clear form",
                        type="button",
                        variant="soft",
                        on_click=InventoryState.new_book,
                    ),

                    spacing="3",
                    wrap="wrap",
                    width="100%",
                ),

                align="start",
                width="100%",
                spacing="4",
            ),

            on_submit=InventoryState.save_book,
            width="100%",
        ),

        class_name="content-panel",
        align="start",
        width="100%",
        spacing="4",
    )
    
def inventory_row(book: rx.Var[dict[str, str]]) -> rx.Component:
    return rx.table.row(
        rx.table.cell(book["title"]),
        rx.table.cell(book["authors"]),
        rx.table.cell(book["isbn"]),

        rx.table.cell(
            rx.cond(
                book["price"] != "",
                "$" + book["price"],
                "Unavailable",
            ),
        ),

        rx.table.cell(
            rx.cond(
                book["rental_price"] != "",
                "$" + book["rental_price"],
                "Unavailable",
            ),
        ),

        rx.table.cell(
            rx.cond(
                book["copies_available"] == "0",
                rx.badge("0", color_scheme="red"),
                rx.text(book["copies_available"]),
            ),
        ),

        rx.table.cell(
            rx.button(
                "Edit",
                on_click=InventoryState.select_book(book["id"]),
            ),
        ),
    )
    
def inventory_table() -> rx.Component:
    return rx.table.root(
        rx.table.header(
            rx.table.row(
                rx.table.column_header_cell("Title"),
                rx.table.column_header_cell("Author"),
                rx.table.column_header_cell("ISBN"),
                rx.table.column_header_cell("Purchase"),
                rx.table.column_header_cell("Rent"),
                rx.table.column_header_cell("Copies"),
                rx.table.column_header_cell("Actions"),
            ),
        ),

        rx.table.body(
            rx.foreach(
                InventoryState.inventory,
                inventory_row,
            ),
        ),

        width="100%",
        min_width="800px",
    )
    
def manager_inventory_page() -> rx.Component:
    return rx.container(
        rx.vstack(
            rx.flex(
                rx.heading("Inventory Management", size="8"),

                rx.button(
                    "Refresh inventory",
                    variant="soft",
                    on_click=InventoryState.load_inventory,
                ),

                justify="between",
                align="center",
                width="100%",
                wrap="wrap",
                spacing="3",
            ),

            rx.text(
                InventoryState.inventory_error,
                class_name="error-text",
            ),

            rx.text(
                InventoryState.message,
                class_name="success-text",
            ),

            rx.cond(
                InventoryState.loaded
                & (AuthState.role == "manager"),

                rx.vstack(
                    book_form(),

                    rx.vstack(
                        rx.heading("Books", size="5"),

                        rx.text(
                            InventoryState.inventory.length(),
                            " books",
                            class_name="muted-text",
                        ),

                        rx.box(
                            inventory_table(),
                            class_name="table-scroll",
                        ),

                        class_name="content-panel",
                        align="start",
                        width="100%",
                        spacing="3",
                    ),

                    width="100%",
                    align="start",
                    spacing="5",
                ),
            ),

            align="start",
            width="100%",
            spacing="4",
        ),

        size="4",
        padding_y="2rem",
    )