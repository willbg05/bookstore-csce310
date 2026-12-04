import asyncio
import reflex as rx
import requests

from ...state import AuthState
from ...pricing import display_price

from ...api.manager import (
    fetch_manager_order,
    set_payment_status,
    fetch_bill,
)


class ManagerOrderDetailsState(AuthState):
    error: str = ""
    loaded: bool = False

    def _handle_error(self, exc):
        status = (
            exc.response.status_code
            if exc.response is not None
            else None
        )

        if status in (401, 403):
            self.manager_order = {}
            self.manager_order_items = []
            self.manager_orders = []
            self.loaded = False

            if status == 401:
                self.token = ""
                self.role = ""
                self.cart_items = []
                self.last_order_id = ""
                return rx.redirect("/login")

            self.role = "customer"
            return rx.redirect("/books")

        if status == 404:
            self.error = "Order not found."
        else:
            self.error = "Could not complete the request."
            
    async def _load_order(self):
        self.error = ""
        self.loaded = False
        self.manager_order = {}
        self.manager_order_items = []

        if not self.token:
            return rx.redirect("/login")

        try:
            order = await asyncio.to_thread(
                fetch_manager_order,
                self.token,
                self.manager_order_id,
            )

        except requests.HTTPError as exc:
            return self._handle_error(exc)

        except requests.RequestException:
            self.error = "Could not reach the order service."
            return

        self.role = "manager"

        self.manager_order = {
            "order_id": str(order["order_id"]),
            "username": order["username"],
            "created_at": order["created_at"],
            "total": display_price(order["total_cents"]),
            "payment_status": order["payment_status"],
        }

        self.manager_order_items = [
            {
                "title": item["title"],
                "item_type": item["item_type"],
                "price": display_price(item["unit_price_cents"]),
            }
            for item in order["items"]
        ]

        self.loaded = True

    @rx.event
    async def load_order(self):
        return await self._load_order()
    
    @rx.event
    async def change_status(self, status: str):
        self.error = ""

        if not self.token:
            return rx.redirect("/login")

        try:
            await asyncio.to_thread(
                set_payment_status,
                self.token,
                self.manager_order_id,
                status,
            )

        except requests.HTTPError as exc:
            return self._handle_error(exc)

        except requests.RequestException:
            self.error = "Could not update payment status."
            return

        return await self._load_order()
    
    @rx.event
    async def download_bill(self):
        self.error = ""

        if not self.token:
            return rx.redirect("/login")

        try:
            bill = await asyncio.to_thread(
                fetch_bill,
                self.token,
                self.manager_order_id,
            )

        except requests.HTTPError as exc:
            return self._handle_error(exc)

        except requests.RequestException:
            self.error = "Could not download the bill."
            return

        return rx.download(
            data=bill,
            filename=f"order_{self.manager_order_id}.html",
        )
        
def order_item_row(item: rx.Var[dict[str, str]]) -> rx.Component:
    return rx.table.row(
        rx.table.cell(item["title"]),
        rx.table.cell(item["item_type"]),
        rx.table.cell(item["price"]),
    )
    
def manager_order_details_page() -> rx.Component:
    return rx.container(
        rx.vstack(
            rx.link("Back to orders", href="/manager/orders"),

            rx.heading("Order details", size="8"),

            rx.text(
                ManagerOrderDetailsState.error,
                class_name="error-text",
            ),

            rx.cond(
                ManagerOrderDetailsState.loaded
                & (AuthState.role == "manager"),

                rx.vstack(
                    rx.flex(
                        rx.heading(
                            "Order #",
                            AuthState.manager_order["order_id"],
                            size="6",
                        ),

                        rx.cond(
                            AuthState.manager_order["payment_status"] == "paid",
                            rx.badge("Paid", color_scheme="green"),
                            rx.badge("Pending", color_scheme="amber"),
                        ),

                        justify="between",
                        align="center",
                        width="100%",
                    ),

                    rx.grid(
                        rx.vstack(
                            rx.text(
                                "Customer",
                                class_name="muted-text",
                                size="2",
                            ),

                            rx.text(
                                AuthState.manager_order["username"],
                                weight="medium",
                            ),

                            align="start",
                            spacing="1",
                        ),

                        rx.vstack(
                            rx.text(
                                "Order date",
                                class_name="muted-text",
                                size="2",
                            ),

                            rx.text(
                                AuthState.manager_order["created_at"],
                                weight="medium",
                            ),

                            align="start",
                            spacing="1",
                        ),

                        columns=rx.breakpoints(initial="1", sm="2"),
                        width="100%",
                        spacing="4",
                    ),

                    rx.divider(),

                    rx.box(
                        rx.table.root(
                            rx.table.header(
                                rx.table.row(
                                    rx.table.column_header_cell("Title"),
                                    rx.table.column_header_cell("Type"),
                                    rx.table.column_header_cell("Price"),
                                ),
                            ),

                            rx.table.body(
                                rx.foreach(
                                    AuthState.manager_order_items,
                                    order_item_row,
                                ),
                            ),

                            width="100%",
                        ),

                        class_name="table-scroll",
                    ),

                    rx.flex(
                        rx.text("Total", weight="medium"),
                        rx.heading(
                            AuthState.manager_order["total"],
                            size="6",
                        ),
                        justify="between",
                        align="center",
                        width="100%",
                    ),

                    rx.divider(),

                    rx.flex(
                        rx.button(
                            "Mark as paid",

                            on_click=ManagerOrderDetailsState.change_status(
                                "paid"
                            ),

                            disabled=(
                                AuthState.manager_order["payment_status"] == "paid"
                            ),
                        ),

                        rx.button(
                            "Mark as pending",
                            variant="soft",

                            on_click=ManagerOrderDetailsState.change_status(
                                "pending"
                            ),

                            disabled=(
                                AuthState.manager_order["payment_status"] == "pending"
                            ),
                        ),

                        rx.button(
                            "Download bill",
                            variant="outline",
                            on_click=ManagerOrderDetailsState.download_bill,
                        ),

                        wrap="wrap",
                        spacing="3",
                        width="100%",
                    ),

                    class_name="content-panel",
                    align="start",
                    width="100%",
                    spacing="4",
                ),
            ),

            align="start",
            width="100%",
            spacing="4",
        ),

        size="3",
        padding_y="2rem",
    )