import os
import random

from datetime import datetime, time, timedelta
from getpass import getpass

import requests

from app.book_database import (
    books_collection,
    reviews_collection,
)

from app.order_database import connect_orders_db


AUTH_URL = os.getenv(
    "AUTH_URL",
    "http://127.0.0.1:8081",
).rstrip("/")

SEED = "bookbag-demo-v1"


BOOKS = [
    ("The Glass Orchard", "Mira Vale"),
    ("Beyond the Meridian", "Owen Reed"),
    ("A City of Paper", "Juniper Ellis"),
    ("The Last Lighthouse", "Nora Finch"),
    ("Letters from the Coast", "Iris Lane"),
    ("The Silent Atlas", "Elliot Shaw"),
    ("The Long Way Home", "Sasha Blake"),
    ("Winter in June", "June Signals"),
    ("Beneath the Cedar Sky", "Mira Vale"),
    ("The Clockmaker's Daughter", "Elliot Shaw"),
    ("A River of Stars", "Nora Finch"),
    ("Midnight at the Station", "Owen Reed"),
    ("The Garden of Small Things", "Juniper Ellis"),
    ("Maps of the Unseen", "Iris Lane"),
    ("The Mountain Between Us", "Sasha Blake"),
    ("The Blue Hour", "June Signals"),
    ("Signals from the Harbor", "Mira Vale"),
    ("The House on Willow Street", "Nora Finch"),
    ("The Arithmetic of Rain", "Elliot Shaw"),
    ("The Quiet Observatory", "Owen Reed"),
    ("A Thousand Autumns", "Iris Lane"),
    ("The Language of Birds", "Juniper Ellis"),
    ("The Midnight Library Keeper", "Sasha Blake"),
    ("A Field of Lanterns", "June Signals"),
    ("The Geometry of Light", "Mira Vale"),
    ("The Westbound Train", "Owen Reed"),
    ("Notes from a Distant Shore", "Nora Finch"),
    ("The Winter Cartographer", "Iris Lane"),
    ("The Museum of Lost Letters", "Elliot Shaw"),
    ("The Valley of Echoes", "Sasha Blake"),
    ("Under a Copper Moon", "June Signals"),
    ("The Wildflower Almanac", "Juniper Ellis"),
    ("The Far Side of Morning", "Mira Vale"),
    ("The Forgotten Footpath", "Iris Lane"),
    ("The Sky Between Pages", "Nora Finch"),
    ("When the Tide Turns", "Owen Reed"),
]


COMMENTS = {
    1: [
        "Not quite what I expected.",
        "I struggled to finish it.",
    ],
    2: [
        "Interesting idea, but the pacing felt slow.",
        "Some good moments, but not my favorite.",
    ],
    3: [
        "An enjoyable read overall.",
        "Good writing, though the ending felt rushed.",
    ],
    4: [
        "Engaging from start to finish.",
        "Well written and worth reading.",
        "I really enjoyed the characters.",
    ],
    5: [
        "Couldn't put it down!",
        "A wonderful read. Highly recommended.",
        "One of my favorite books this year.",
    ],
}

def demo_isbn(index):
    # Generate a reproducible ISBN-13 with a valid checksum.
    digits = f"978000100{index:03d}"

    total = sum(
        int(d) * (1 if i % 2 == 0 else 3)
        for i, d in enumerate(digits)
    )

    return digits + str((-total) % 10)


def seed_books():
    rng = random.Random(310)
    books = []

    for i, (title, authors) in enumerate(BOOKS, start=1):

        price = rng.choice([
            1299, 1499, 1695, 1895,
            1999, 2299, 2499, 2999, 3499,
        ])

        isbn = demo_isbn(i)

        books_collection.update_one(
            {"isbn": isbn},

            {
                "$setOnInsert": {
                    "title": title,
                    "authors": authors,
                    "isbn": isbn,
                    "price_cents": price,

                    "rental_price_cents": (
                        None
                        if i % 5 == 0
                        else rng.choice([399, 499, 599, 799])
                    ),

                    "copies_available": (
                        0
                        if i % 9 == 0
                        else rng.randint(2, 24)
                    ),

                    "demo_seed": SEED,
                },
            },

            upsert=True,
        )

        book = books_collection.find_one(
            {"isbn": isbn}
        )

        if book.get("demo_seed") != SEED:
            raise RuntimeError(
                f"ISBN {isbn} belongs to a non-demo book."
            )

        books.append(book)

    return books

def register_customers(password):
    usernames = [
        f"demo_reader_{i:02d}"
        for i in range(1, 17)
    ]

    for username in usernames:
        response = requests.post(
            f"{AUTH_URL}/auth/register",

            json={
                "username": username,
                "password": password,
                "email": f"{username}@example.com",
            },

            timeout=10,
        )

        # A 409 means this username already exists.
        if response.status_code != 409:
            response.raise_for_status()

    return usernames

def get_customer_ids(cursor, usernames):
    user_ids = []

    for username in usernames:
        cursor.execute(
            """
            SELECT id, role, email
            FROM users
            WHERE username = %s
            """,
            (username,),
        )

        row = cursor.fetchone()

        if (
            not row
            or row[1] != "customer"
            or row[2] != f"{username}@example.com"
        ):
            raise RuntimeError(
                f"Unexpected or missing demo account: {username}"
            )

        user_ids.append(row[0])

    return user_ids

def seed_reviews(books, user_ids):
    rng = random.Random(311)
    count = 0

    # Leave the final three books without reviews.
    for i, book in enumerate(books[:-3]):

        reviewers = rng.sample(
            user_ids,
            rng.randint(4, 10),
        )

        weights = (
            [0, 0, 1, 3, 8]
            if i < 8
            else [1, 2, 3, 5, 4]
        )

        for user_id in reviewers:

            rating = rng.choices(
                [1, 2, 3, 4, 5],
                weights=weights,
            )[0]

            result = reviews_collection.update_one(
                {
                    "book_id": book["_id"],
                    "user_id": user_id,
                },

                {
                    "$setOnInsert": {
                        "rating": rating,
                        "comment": rng.choice(
                            COMMENTS[rating]
                        ),
                    },
                },

                upsert=True,
            )

            count += result.upserted_id is not None

    return count

def seed_orders(cursor, books, user_ids):
    rng = random.Random(312)

    now = datetime.now()
    today = now.date()

    created_count = 0

    for user_id in user_ids:

        # Avoid duplicating the seeded orders on later runs.
        cursor.execute(
            """
            SELECT 1
            FROM orders
            WHERE user_id = %s
            LIMIT 1
            """,
            (user_id,),
        )

        already_seeded = cursor.fetchone() is not None

        for i in range(6):

            # First two orders occur during the current month.
            days_ago = (
                rng.randint(0, today.day - 1)
                if i < 2
                else rng.randint(1, 90)
            )

            created = min(
                datetime.combine(
                    today - timedelta(days=days_ago),
                    time(
                        rng.randint(9, 20),
                        rng.randint(0, 59),
                    ),
                ),
                now,
            )

            status = (
                "pending"
                if i == 0 or rng.random() < 0.12
                else "paid"
            )

            selections = rng.sample(
                books,
                rng.randint(1, 4),
            )

            lines = []

            for book in selections:

                rent = (
                    book.get("rental_price_cents") is not None
                    and rng.random() < 0.35
                )

                kind = "rent" if rent else "buy"

                price = (
                    book["rental_price_cents"]
                    if rent
                    else book["price_cents"]
                )

                lines.append((
                    str(book["_id"]),
                    book["title"],
                    kind,
                    price,
                ))

            if already_seeded:
                continue

            total = sum(
                line[3]
                for line in lines
            )

            cursor.execute(
                """
                INSERT INTO orders (
                    user_id,
                    created_at,
                    payment_status,
                    total_cents
                )
                VALUES (%s, %s, %s, %s)
                """,
                (
                    user_id,
                    created,
                    status,
                    total,
                ),
            )

            order_id = cursor.lastrowid

            cursor.executemany(
                """
                INSERT INTO order_items (
                    order_id,
                    book_id,
                    title,
                    item_type,
                    unit_price_cents
                )
                VALUES (%s, %s, %s, %s, %s)
                """,
                [
                    (order_id, *line)
                    for line in lines
                ],
            )

            created_count += 1

    return created_count


def main():
    print("Synthetic demo data only.")

    print(
        "MongoDB:",
        books_collection.database.name,
    )

    print(
        "MySQL:",
        os.environ["MYSQL_DATABASE"],
    )

    if input("Type SEED to continue: ") != "SEED":
        return

    password = getpass(
        "Demo customer password (reuse on later runs): "
    )

    usernames = register_customers(password)
    books = seed_books()

    connection = connect_orders_db()

    try:
        with connection.cursor() as cursor:

            user_ids = get_customer_ids(
                cursor,
                usernames,
            )

            reviews_created = seed_reviews(
                books,
                user_ids,
            )

            orders_created = seed_orders(
                cursor,
                books,
                user_ids,
            )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

    print(f"Demo books: {len(books)}")
    print(f"Demo customers: {len(usernames)}")
    print(f"New reviews: {reviews_created}")
    print(f"New orders: {orders_created}")

    print(
        "Customer login: demo_reader_01 "
        "(password entered above)"
    )


if __name__ == "__main__":
    main()