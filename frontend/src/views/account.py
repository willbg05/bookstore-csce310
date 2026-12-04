import reflex as rx
import requests

from ..state import AuthState
from ..api.orders import fetch_profile
from ..pricing import display_price


class AccountState(AuthState):
    account_error: str = ""

    @rx.event
    def load_account(self):
        self.account_error = ""
        self.profile_username = ""
        self.profile_email = ""
        self.order_history = []

        if not self.token:
            return rx.redirect("/login")

        try:
            profile = fetch_profile(self.token)

        except requests.HTTPError as exc:
            if exc.response.status_code == 401:
                self.token = ""
                self.role = ""
                self.cart_items = []
                self.last_order_id = ""
                return rx.redirect("/login")

            if exc.response.status_code == 403:
                return rx.redirect("/manager/dashboard")

            self.account_error = "Could not load profile."
            return

        except requests.RequestException:
            self.account_error = "Could not reach the order service."
            return

        self.profile_username = profile["username"]
        self.profile_email = profile.get("email") or "No email provided"

        self.order_history = [
            {
                "id": str(order["order_id"]),
                "date": order["created_at"],
                "total": display_price(order["total_cents"]),
                "status": order["payment_status"],
            }
            for order in profile["orders"]
        ]


def history_row(order: rx.Var[dict[str, str]]) -> rx.Component:
    return rx.hstack(
        rx.link(
            "Order #" + order["id"],
            href="/orders/" + order["id"],
        ),
        rx.text(order["date"]),
        rx.text(order["total"]),
        rx.text(order["status"]),
    )


def account_page() -> rx.Component:
    return rx.container(
        rx.vstack(
            rx.heading("My Account"),
            rx.text(AccountState.account_error, class_name="error-text"),
            rx.text("Username: ", AuthState.profile_username),
            rx.text("Email: ", AuthState.profile_email),

            rx.divider(),

            rx.heading("Order History", size="5"),

            rx.cond(
                AuthState.order_history.length() == 0,
                rx.text("No orders found."),
                rx.foreach(
                    AuthState.order_history,
                    history_row,
                ),
            ),

            align="start",
        ),

        padding_y="2rem",
    )