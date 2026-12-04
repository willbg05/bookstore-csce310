import asyncio
import reflex as rx
import requests

from ...state import AuthState
from ...api.manager import verify_manager


class ManagerState(AuthState):

    authorized: bool = False
    manager_error: str = ""

    @rx.event
    async def load_dashboard(self):
        self.authorized = False
        self.manager_error = ""

        if not self.token:
            return rx.redirect("/login")

        try:
            await asyncio.to_thread(
                verify_manager,
                self.token,
            )

        except requests.HTTPError as exc:
            if exc.response.status_code == 401:
                self.token = ""
                self.role = ""
                self.cart_items = []
                self.last_order_id = ""
                return rx.redirect("/login")

            if exc.response.status_code == 403:
                self.role = "customer"
                return rx.redirect("/books")

            self.manager_error = "Could not authorize manager session."
            return

        except requests.RequestException:
            self.manager_error = "Manager service unavailable."
            return

        self.role = "manager"
        self.authorized = True


def manager_dashboard_page() -> rx.Component:
    return rx.container(
        rx.vstack(
            rx.text(ManagerState.manager_error, class_name="error-text"),

            rx.cond(
                ManagerState.authorized,
                rx.grid(
                    rx.vstack(
                        rx.heading("Order management", size="5"),
                        rx.text("Review orders and update payment statuses."),
                        rx.link(
                            "View orders",
                            href="/manager/orders",
                            class_name="primary-link",
                        ),
                        class_name="page-panel",
                        align="start",
                    ),

                    rx.vstack(
                        rx.heading("Inventory management", size="5"),
                        rx.text("Add books, change prices, and manage available copies."),
                        rx.link(
                            "Manage inventory",
                            href="/manager/books",
                            class_name="primary-link",
                        ),
                        class_name="page-panel",
                        align="start",
                    ),
                    
                    rx.vstack(
                        rx.heading("Sales analytics", size="5"),

                        rx.text(
                            "Review paid revenue, orders and best-selling books."
                        ),

                        rx.link(
                            "View analytics",
                            href="/manager/analytics",
                            class_name="primary-link",
                        ),

                        class_name="page-panel",
                        align="start",
                    ),

                    columns=rx.breakpoints(initial="1", sm="2", lg="3"),
                    spacing="4",
                    width="100%",
                ),
                rx.text("Verifying manager access..."),
            ),

            align="start",
        ),
        padding_y="2rem",
    )