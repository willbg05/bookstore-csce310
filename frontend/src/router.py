from .views.book_details import BookDetailsState, book_details_page
from .views.catalog import CatalogState, catalog_page
from .views.home import home_page


def register_routes(app):
    app.add_page(home_page, route="/")
    app.add_page(
        catalog_page,
        route="/books",
        on_load=CatalogState.load_books,
    )
    app.add_page(
        book_details_page,
        route="/books/[book_id]",
        on_load=BookDetailsState.load_book,
    )