from flask import Blueprint, jsonify, request

from ..services.books import get_book, search_books
from ..services.reviews import get_reviews, save_review, get_top_rated_books
from ..auth import require_user_id


books_bp = Blueprint("books", __name__, url_prefix="/api/books")


@books_bp.get("")
def catalog():
    
    raw_price = request.args.get("max_price_cents")
    max_price_cents = None

    if raw_price is not None:
        if not raw_price.isascii() or not raw_price.isdigit() or len(raw_price) > 19:
            return jsonify({"error": "max_price_cents must be a nonnegative integer"}), 400

        max_price_cents = int(raw_price)
        if max_price_cents > 2**63 - 1:
            return jsonify({"error": "Price exceeds the supported range"}), 400
    
    books = search_books(
        title=request.args.get("title", ""),
        author=request.args.get("author", ""),
        isbn=request.args.get("isbn", ""),
        search=request.args.get("search", ""),
        max_price_cents=max_price_cents,
    )
    return jsonify(books)


@books_bp.get("/<book_id>")
def book_details(book_id):
    book = get_book(book_id)
    if book is None:
        return jsonify({"error": "Book not found"}), 404

    return jsonify(book)

@books_bp.get("/<book_id>/reviews")
def book_reviews(book_id):
    result = get_reviews(book_id)

    if result is None:
        return jsonify(error="Book not found."), 404

    return jsonify(result)


@books_bp.post("/<book_id>/reviews")
def submit_review(book_id):
    user_id = require_user_id()

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify(error="Invalid review."), 400

    try:
        saved = save_review(
            book_id,
            user_id,
            data.get("rating"),
            data.get("comment", ""),
        )

    except ValueError as exc:
        return jsonify(error=str(exc)), 400

    if not saved:
        return jsonify(error="Book not found."), 404

    return jsonify(message="Review saved.")

@books_bp.get("/top-rated")
def top_rated_books():
    return jsonify(
        get_top_rated_books()
    )