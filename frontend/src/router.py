import reflex as rx

from .state import AuthState

from .components.navbar import navbar

from .views.home import (
    HomeState,
    home_page,
)
from .views.login import login_page
from .views.register import register_page
from .views.cart import cart_page
from .views.account import AccountState, account_page


from .views.book_details import (
    BookDetailsState,
    book_details_page
)
from .views.catalog import (
    CatalogState,
    catalog_page
)
from .views.checkout import (
    CheckoutState,
    checkout_page
)
from .views.order_confirmation import (
    OrderConfirmationState,
    order_confirmation_page
)


from .views.manager.dashboard import (
    ManagerState,
    manager_dashboard_page,
)
from .views.manager.orders import (
    ManagerOrdersState,
    manager_orders_page,
)
from .views.manager.order_details import (
    ManagerOrderDetailsState,
    manager_order_details_page,
)
from .views.manager.inventory import (
    InventoryState,
    manager_inventory_page,
)
from .views.manager.analytics import (
    AnalyticsState,
    analytics_page,
)

def with_navbar(page):
    def wrapped_page():
        return rx.vstack(
            navbar(),

            rx.box(
                page(),
                class_name="bookbag-page",
            ),

            class_name="bookbag-shell",
            width="100%",
            spacing="0",
            align="start",
        )

    return wrapped_page

def register_routes(app):
    app.add_page( ## Home
        with_navbar(home_page),
        route="/",
        on_load=HomeState.load_top_books,
    )
    app.add_page( ## Login
        with_navbar(login_page),
        route="/login"
    )
    app.add_page( ## Register
        with_navbar(register_page),
        route="/register",
    )
    app.add_page( ## Accounts
        with_navbar(account_page),
        route="/accounts",
        on_load=AccountState.load_account,
    )
    
    
    app.add_page( ## Catalog
        with_navbar(catalog_page),
        route="/books",
        on_load=CatalogState.load_books,
    )
    app.add_page( ## Book Details
        with_navbar(book_details_page),
        route="/books/[book_id]",
        on_load=BookDetailsState.load_book,
    )
    
    
    app.add_page( ## Cart
        with_navbar(cart_page),
        route="/cart",
        on_load=AuthState.require_cart_login, 
    )
    app.add_page( ## Checkout
        with_navbar(checkout_page),
        route="/checkout",
        on_load=CheckoutState.load_checkout,
    )
    app.add_page( ## Order Confirmation
       with_navbar(order_confirmation_page),
        route="/orders/[order_id]",
        on_load=OrderConfirmationState.load_order,
    )
    
    
    app.add_page( ## Manager Dashboard
        with_navbar(manager_dashboard_page),
        route="/manager/dashboard",
        on_load=ManagerState.load_dashboard,
    )
    app.add_page( ## Manager Orders List
        with_navbar(manager_orders_page),
        route="/manager/orders",
        on_load=ManagerOrdersState.load_orders,
    )
    app.add_page( ## Manager Order Details
        with_navbar(manager_order_details_page),
        route="/manager/orders/[manager_order_id]",
        on_load=ManagerOrderDetailsState.load_order,
    )
    app.add_page(  ## Manager Inventory Editor
        with_navbar(manager_inventory_page),
        route="/manager/books",
        on_load=InventoryState.load_inventory,
    )
    app.add_page( ## Manager Analytics
        with_navbar(analytics_page),
        route="/manager/analytics",
        on_load=AnalyticsState.load_analytics,
    )
    
    