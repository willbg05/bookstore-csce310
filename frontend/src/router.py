from .views.catalog import catalog_page
from .views.home import home_page


def register_routes(app):
    app.add_page(home_page, route="/")
    app.add_page(catalog_page, route="/books")