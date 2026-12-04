import reflex as rx
import requests

from ...state import AuthState
from ...api.manager import verify_manager


class ManagerState(AuthState):

    authorized: bool = False
    manager_error: str = ""

    @rx.event
    def load_dashboard(self):
        self.authorized = False
        self.manager_error = ""

        if not self.token:
            return rx.redirect("/login")

        try:
            verify_manager(self.token)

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
            rx.text(ManagerState.manager_error),

            rx.cond(
                ManagerState.authorized,
                rx.vstack(
                    rx.heading("Manager Dashboard"),
                    rx.text("Welcome to the manager interface."),
                    rx.link(
                        "Manage orders",
                        href="/manager/orders",
                    ),
                    rx.link(
                        "Manage inventory",
                        href="/manager/books",
                    ),
                    align="start",
                ),
                rx.text("Verifying manager access..."),
            ),

            align="start",
        ),
        padding_y="2rem",
    )