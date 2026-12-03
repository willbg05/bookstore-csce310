from .views.book_details import BookDetailsState, book_details_page
from .views.catalog import CatalogState, catalog_page
from .views.home import home_page
from .views.login import login_page
from .views.cart import cart_page
from .views.checkout import CheckoutState, checkout_page
from .views.order_confirmation import OrderConfirmationState, order_confirmation_page

from .state import AuthState


def register_routes(app):
    app.add_page( ## Home
        home_page,
        route="/"
    )
    app.add_page( ## Catalog
        catalog_page,
        route="/books",
        on_load=CatalogState.load_books,
    )
    app.add_page( ## Book Details
        book_details_page,
        route="/books/[book_id]",
        on_load=BookDetailsState.load_book,
    )
    app.add_page( ## Login
        login_page,
        route="/login"
    )
    app.add_page(
        cart_page,
        route="/cart",
        on_load=AuthState.require_cart_login, 
    )
    app.add_page(
        checkout_page,
        route="/checkout",
        on_load=CheckoutState.load_checkout,
    )
    app.add_page(
        order_confirmation_page,
        route="/orders/[order_id]",
        on_load=OrderConfirmationState.load_order,
    )