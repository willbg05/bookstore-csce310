from bson import ObjectId

from .books import get_book
from ..book_database import (
    reviews_collection,
    books_collection,
)


reviews_collection.create_index(
    [
        ("book_id", 1),
        ("user_id", 1),
    ],
    unique=True,
)


def get_reviews(book_id):
    if not ObjectId.is_valid(book_id):
        return None

    if get_book(book_id) is None:
        return None

    reviews = list(
        reviews_collection.find(
            {"book_id": ObjectId(book_id)},
            {
                "_id": 0,
                "rating": 1,
                "comment": 1,
            },
        )
    )

    average = (
        sum(review["rating"] for review in reviews) / len(reviews)
        if reviews
        else 0
    )

    return {
        "average_rating": round(average, 1),
        "review_count": len(reviews),
        "reviews": reviews,
    }


def save_review(book_id, user_id, rating, comment):
    if get_book(book_id) is None:
        return False

    if type(rating) is not int or not 1 <= rating <= 5:
        raise ValueError("Rating must be an integer from 1 to 5.")

    if not isinstance(comment, str) or len(comment) > 1000:
        raise ValueError("Invalid review comment.")

    reviews_collection.update_one(
        {
            "book_id": ObjectId(book_id),
            "user_id": user_id,
        },
        {
            "$set": {
                "rating": rating,
                "comment": comment.strip(),
            }
        },
        upsert=True,
    )

    return True

def get_top_rated_books(limit=10):
    pipeline = [
        {
            "$group": {
                "_id": "$book_id",
                "average_rating": {
                    "$avg": "$rating",
                },
                "review_count": {
                    "$sum": 1,
                },
            },
        },

        {
            "$sort": {
                "average_rating": -1,
                "review_count": -1,
                "_id": 1,
            },
        },

        {
            "$lookup": {
                "from": books_collection.name,
                "localField": "_id",
                "foreignField": "_id",
                "as": "book",
            },
        },

        {
            "$unwind": "$book",
        },

        {
            "$limit": limit,
        },

        {
            "$project": {
                "_id": 1,
                "title": "$book.title",
                "authors": "$book.authors",
                "price_cents": "$book.price_cents",
                "average_rating": {
                    "$round": [
                        "$average_rating",
                        1,
                    ],
                },
                "review_count": 1,
            },
        },
    ]

    books = list(
        reviews_collection.aggregate(pipeline)
    )

    for book in books:
        book["_id"] = str(book["_id"])

    return books