from flask import Blueprint, jsonify, request

from ..services.books import get_book, search_books


books_bp = Blueprint("books", __name__, url_prefix="/api/books")


@books_bp.get("")
def catalog():
    books = search_books(
        title=request.args.get("title", ""),
        author=request.args.get("author", ""),
        isbn=request.args.get("isbn", ""),
    )
    return jsonify(books)


@books_bp.get("/<book_id>")
def book_details(book_id):
    book = get_book(book_id)
    if book is None:
        return jsonify({"error": "Book not found"}), 404

    return jsonify(book)