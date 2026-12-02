import reflex as rx
import requests

from .api import auth



class AuthState(rx.State):
    token: str = rx.LocalStorage("", name="bookstore_session")
    auth_error: str = ""

    @rx.event
    def sign_in(self, fields: dict):
        self.auth_error = ""
        username = fields.get("username", "").strip()
        password = fields.get("password", "")

        if not username or not password:
            self.auth_error = "Enter your username and password."
            return

        try:
            self.token = auth.login(username, password)
        except requests.HTTPError as exc:
            if exc.response is not None and exc.response.status_code == 401:
                self.auth_error = "Incorrect username or password."
            else:
                self.auth_error = "Login failed. Please try again."
            return
        except requests.RequestException:
            self.auth_error = "Could not reach the login service."
            return

        return rx.redirect("/books")

    @rx.event
    def sign_out(self):
        self.auth_error = ""

        if self.token:
            try:
                auth.logout(self.token)
            except requests.RequestException:
                self.auth_error = "Could not confirm logout. Please try again."
                return

        self.token = ""
        return rx.redirect("/")