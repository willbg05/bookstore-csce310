import reflex as rx
import requests
import asyncio

from ..state import AuthState
from ..api.orders import fetch_profile
from ..pricing import display_price


class AccountState(AuthState):
    account_error: str = ""
    account_loaded: bool = False

    @rx.event
    async def load_account(self):
        self.account_loaded = False
        self.account_error = ""
        self.profile_username = ""
        self.profile_email = ""

        if not self.token:
            return rx.redirect("/login")

        try:
            profile = await asyncio.to_thread(
                fetch_profile,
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
        self.account_loaded = True


def history_row(order: rx.Var[dict[str, str]]) -> rx.Component:
    return rx.table.row(
        rx.table.cell(
            rx.link(
                "Order #" + order["id"],
                href="/orders/" + order["id"],
                weight="medium",
            ),
        ),

        rx.table.cell(order["date"]),

        rx.table.cell(order["total"]),

        rx.table.cell(
            rx.cond(
                order["status"] == "paid",

                rx.badge(
                    "Paid",
                    color_scheme="green",
                ),

                rx.badge(
                    "Pending",
                    color_scheme="amber",
                ),
            ),
        ),
    )
    
def profile_panel() -> rx.Component:
    return rx.vstack(
        rx.hstack(
            rx.box(
                rx.icon(
                    "user-round",
                    size=28,
                    color="var(--bookbag-primary)",
                ),
                background="#e2ebe4",
                border_radius="50%",
                padding="12px",
            ),

            rx.vstack(
                rx.heading(
                    "Profile information",
                    size="5",
                ),

                rx.text(
                    "Customer account",
                    class_name="muted-text",
                    size="2",
                ),

                spacing="1",
                align="start",
            ),

            align="center",
            spacing="4",
        ),

        rx.divider(),

        rx.grid(
            rx.vstack(
                rx.text(
                    "Username",
                    class_name="muted-text",
                    size="2",
                ),

                rx.text(
                    AuthState.profile_username,
                    weight="medium",
                ),

                spacing="1",
                align="start",
            ),

            rx.vstack(
                rx.text(
                    "Email address",
                    class_name="muted-text",
                    size="2",
                ),

                rx.text(
                    AuthState.profile_email,
                    weight="medium",
                    overflow_wrap="anywhere",
                ),

                spacing="1",
                align="start",
            ),

            columns=rx.breakpoints(
                initial="1",
                sm="2",
            ),

            spacing="5",
            width="100%",
        ),

        class_name="content-panel",
        width="100%",
        spacing="4",
        align="start",
    )
    
def history_panel() -> rx.Component:
    return rx.vstack(
        rx.flex(
            rx.heading(
                "Order History",
                size="5",
            ),

            rx.text(
                AuthState.order_history.length(),
                " orders",
                class_name="muted-text",
            ),

            justify="between",
            align="center",
            width="100%",
        ),

        rx.cond(
            AuthState.order_history.length() == 0,

            rx.text(
                "You have not placed any orders yet.",
                class_name="muted-text",
            ),

            rx.box(
                rx.table.root(
                    rx.table.header(
                        rx.table.row(
                            rx.table.column_header_cell(
                                "Order"
                            ),
                            rx.table.column_header_cell(
                                "Date"
                            ),
                            rx.table.column_header_cell(
                                "Total"
                            ),
                            rx.table.column_header_cell(
                                "Payment Status"
                            ),
                        ),
                    ),

                    rx.table.body(
                        rx.foreach(
                            AuthState.order_history,
                            history_row,
                        ),
                    ),

                    width="100%",
                    min_width="560px",
                ),

                class_name="table-scroll",
            ),
        ),

        class_name="content-panel",
        width="100%",
        spacing="4",
        align="start",
    )


def account_page() -> rx.Component:
    return rx.container(
        rx.vstack(
            rx.heading(
                "My Account",
                size="8",
                font_family="Georgia, serif",
                color="var(--bookbag-primary)",
            ),

            rx.text(
                "View your profile and previous orders.",
                class_name="muted-text",
            ),

            rx.cond(
                AccountState.account_error != "",

                rx.text(
                    AccountState.account_error,
                    class_name="error-text",
                ),

                rx.cond(
                    AccountState.account_loaded
                    & (AuthState.token != "")
                    & (AuthState.role == "customer"),

                    rx.vstack(
                        profile_panel(),
                        history_panel(),

                        rx.link(
                            "Continue browsing",
                            href="/books",
                            class_name="primary-link",
                        ),

                        align="start",
                        width="100%",
                        spacing="5",
                    ),

                    rx.text(
                        "Loading account...",
                        class_name="muted-text",
                    ),
                ),
            ),

            align="start",
            width="100%",
            spacing="5",
        ),

        size="4",
        padding_y="2rem",
    )