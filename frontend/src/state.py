import reflex as rx
import requests
import asyncio

from .api import auth



class AuthState(rx.State):
    token: str = rx.LocalStorage("", name="bookstore_session")
    role: str = rx.LocalStorage("", name="bookstore_role")
    last_order_id: str = rx.LocalStorage(
        "",
        name="bookstore_last_order",
    )
    manager_orders: list[dict[str, str]] = []
    manager_order: dict[str, str] = {}
    manager_order_items: list[dict[str,str]]= []
    auth_error: str = ""
    cart_items: list[dict[str, str]] = []
    profile_username: str = ""
    profile_email: str = ""
    order_history: list[dict[str,str]] = []
    sales_summary: dict[str, str] = {}
    report_orders: list[dict[str, str]] = []
    best_sellers: list[dict[str, str]] = []

    @rx.var
    def cart_book_ids(self) -> list[str]:
        return [item["id"] for item in self.cart_items]

    @rx.event
    def remove_from_cart(self, book_id: str):
        self.cart_items = [
            item for item in self.cart_items if item["id"] != book_id
        ]

    @rx.event
    def empty_cart(self):
        self.cart_items = []
        return rx.redirect("/")

    @rx.event
    def require_cart_login(self):
        if not self.token:
            return rx.redirect("/login")

        if self.role != "customer":
            return rx.redirect("/manager/dashboard")
        
    @rx.event
    async def sign_in(self, fields: dict):
        self.auth_error = ""
        username = fields.get("username", "").strip()
        password = fields.get("password", "")

        if not username or not password:
            self.auth_error = "Enter your username and password."
            return

        try:
            session = await asyncio.to_thread(
                auth.login,
                username,
                password,
            )
            self.token = session["token"]
            self.role = session["role"]
            self.cart_items = []
            self.manager_orders = []
            self.manager_order = {}
            self.manager_order_items = []
            self.last_order_id = ""
            self.profile_username = ""
            self.profile_email = ""
            self.order_history = []
            self.sales_summary = {}
            self.report_orders = []
            self.best_sellers = []
            
        except requests.HTTPError as exc:
            if exc.response is not None and exc.response.status_code == 401:
                self.auth_error = "Incorrect username or password."
            else:
                self.auth_error = "Login failed. Please try again."
            return
        except requests.RequestException:
            self.auth_error = "Could not reach the login service."
            return

        if self.role == "manager":
            return rx.redirect("/manager/dashboard")

        return rx.redirect("/books")

    @rx.event
    async def sign_out(self):
        self.auth_error = ""

        if self.token:
            try:
                await asyncio.to_thread(
                    auth.logout,
                    self.token,
                )
            except requests.RequestException:
                self.auth_error = "Could not confirm logout. Please try again."
                return

        self.token = ""
        self.role = ""
        self.cart_items = []
        self.manager_orders = []
        self.manager_order = {}
        self.manager_order_items = []
        self.last_order_id = ""
        self.profile_username = ""
        self.profile_email = ""
        self.order_history = []
        self.sales_summary = {}
        self.report_orders = []
        self.best_sellers = []

        return rx.redirect("/")
        
    @rx.event
    async def register(self, fields: dict):
        self.auth_error = ""

        if fields["password"] != fields["confirm_password"]:
            self.auth_error = "Passwords do not match."
            return

        try:
            await asyncio.to_thread(
                auth.register,
                fields["username"],
                fields["password"],
                fields["email"],
            )

        except requests.HTTPError as exc:
            try:
                self.auth_error = exc.response.json()["error"]
            except (ValueError, KeyError):
                self.auth_error = "Registration failed."
            return

        except requests.RequestException:
            self.auth_error = "Authentication service unavailable."
            return

        return rx.redirect("/login")
        
    
    