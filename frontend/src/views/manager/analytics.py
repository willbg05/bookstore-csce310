import asyncio
from datetime import date

import reflex as rx
import requests

from ...state import AuthState
from ...api.manager import fetch_analytics
from ...pricing import display_price
from .orders import order_row


class AnalyticsState(AuthState):
    analytics_error: str = ""
    start_date: str = ""
    end_date: str = ""
    report_loaded: bool = False

    async def _load_report(self, start, end):
        self.analytics_error = ""
        self.report_loaded = False
        self.sales_summary = {}
        self.report_orders = []
        self.best_sellers = []

        if not self.token:
            return rx.redirect("/login")

        try:
            report = await asyncio.to_thread(
                fetch_analytics,
                self.token,
                start,
                end,
            )

        except requests.HTTPError as exc:
            status = (
                exc.response.status_code
                if exc.response is not None
                else None
            )

            if status in (401, 403):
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

            self.analytics_error = (
                "Invalid date range."
                if status == 400
                else "Could not load report."
            )

            return

        except requests.RequestException:
            self.analytics_error = "Could not reach the order service."
            return

        self.role = "manager"

        self.sales_summary = {
            "orders": str(report["total_orders"]),
            "paid_orders": str(report["paid_orders"]),
            "revenue": display_price(report["revenue_cents"]),
        }

        self.report_orders = [
            {
                "order_id": str(order["order_id"]),
                "username": order["username"],
                "created_at": order["created_at"],
                "total": display_price(order["total_cents"]),
                "payment_status": order["payment_status"],
            }
            for order in report["orders"]
        ]

        self.best_sellers = [
            {
                "title": book["title"],
                "units": str(book["units_sold"]),
            }
            for book in report["best_sellers"]
        ]

        self.report_loaded = True

    @rx.event
    async def load_analytics(self):
        today = date.today()

        self.start_date = today.replace(day=1).isoformat()
        self.end_date = today.isoformat()

        return await self._load_report(
            self.start_date,
            self.end_date,
        )

    @rx.event
    def set_start_date(self, value: str):
        self.start_date = value

    @rx.event
    def set_end_date(self, value: str):
        self.end_date = value

    @rx.event
    async def generate_report(self, fields: dict):
        self.start_date = fields.get("start", "")
        self.end_date = fields.get("end", "")

        return await self._load_report(
            self.start_date,
            self.end_date,
        )
        
def metric(label, value):
    return rx.vstack(
        rx.text(label, class_name="muted-text"),
        rx.heading(value, size="7"),
        class_name="content-panel",
        align="start",
        width="100%",
    )


def bestseller_row(book: rx.Var[dict[str, str]]) -> rx.Component:
    return rx.table.row(
        rx.table.cell(book["title"]),
        rx.table.cell(book["units"]),
    )
    
def analytics_page() -> rx.Component:
    return rx.container(
        rx.vstack(
            rx.heading("Sales analytics", size="8"),

            rx.form(
                rx.flex(
                    rx.vstack(
                        rx.text("Start date"),

                        rx.input(
                            name="start",
                            type="date",
                            value=AnalyticsState.start_date,
                            on_change=AnalyticsState.set_start_date,
                            required=True,
                        ),

                        align="start",
                    ),

                    rx.vstack(
                        rx.text("End date"),

                        rx.input(
                            name="end",
                            type="date",
                            value=AnalyticsState.end_date,
                            on_change=AnalyticsState.set_end_date,
                            required=True,
                        ),

                        align="start",
                    ),

                    rx.button(
                        "Generate report",
                        type="submit",
                    ),

                    align="end",
                    wrap="wrap",
                    spacing="4",
                ),

                on_submit=AnalyticsState.generate_report,
                class_name="content-panel",
                width="100%",
            ),

            rx.text(
                AnalyticsState.analytics_error,
                class_name="error-text",
            ),

            rx.cond(
                AnalyticsState.report_loaded
                & (AuthState.role == "manager"),

                rx.vstack(
                    rx.grid(
                        metric(
                            "All orders",
                            AuthState.sales_summary["orders"],
                        ),

                        metric(
                            "Paid orders",
                            AuthState.sales_summary["paid_orders"],
                        ),

                        metric(
                            "Paid revenue",
                            AuthState.sales_summary["revenue"],
                        ),

                        columns=rx.breakpoints(initial="1", sm="3"),
                        spacing="4",
                        width="100%",
                    ),

                    rx.vstack(
                        rx.heading("Best sellers", size="5"),

                        rx.text(
                            "Paid purchases only",
                            class_name="muted-text",
                            size="2",
                        ),

                        rx.cond(
                            AuthState.best_sellers.length() == 0,

                            rx.text("No paid purchases in this period."),

                            rx.table.root(
                                rx.table.header(
                                    rx.table.row(
                                        rx.table.column_header_cell("Book"),
                                        rx.table.column_header_cell("Units sold"),
                                    ),
                                ),

                                rx.table.body(
                                    rx.foreach(
                                        AuthState.best_sellers,
                                        bestseller_row,
                                    ),
                                ),

                                width="100%",
                            ),
                        ),

                        class_name="content-panel",
                        align="start",
                        width="100%",
                        spacing="3",
                    ),

                    rx.vstack(
                        rx.heading("Orders in period", size="5"),

                        rx.cond(
                            AuthState.report_orders.length() == 0,

                            rx.text("No orders in this period."),

                            rx.box(
                                rx.table.root(
                                    rx.table.header(
                                        rx.table.row(
                                            rx.table.column_header_cell("Order ID"),
                                            rx.table.column_header_cell("Customer"),
                                            rx.table.column_header_cell("Date"),
                                            rx.table.column_header_cell("Total"),
                                            rx.table.column_header_cell("Payment Status"),
                                        ),
                                    ),

                                    rx.table.body(
                                        rx.foreach(
                                            AuthState.report_orders,
                                            order_row,
                                        ),
                                    ),

                                    width="100%",
                                    min_width="620px",
                                ),

                                class_name="table-scroll",
                            ),
                        ),

                        class_name="content-panel",
                        align="start",
                        width="100%",
                        spacing="3",
                    ),

                    align="start",
                    width="100%",
                    spacing="4",
                ),
            ),

            align="start",
            width="100%",
            spacing="4",
        ),

        size="4",
        padding_y="2rem",
    )