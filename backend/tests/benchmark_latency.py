import requests
import time
import statistics
import math
import csv
import secrets

from datetime import date, timedelta
from getpass import getpass


# Server URLs
AUTH = "http://127.0.0.1:8081"
API = "http://127.0.0.1:5000/api"

# Benchmark configuration
N = 20
WARMUP = 2
THRESHOLD = 500

results = []

run_id = secrets.token_hex(4)
output_file = f"benchmark_results_{run_id}.csv"

demo_password = secrets.token_urlsafe(18)
demo_username = f"benchmark_{run_id}"

isbn_base = secrets.randbelow(999900)


def send(method, url, token=None, body=None, params=None):
    headers = {}

    if token:
        headers["Authorization"] = f"Bearer {token}"

    return requests.request(
        method,
        url,
        headers=headers,
        json=body,
        params=params,
        timeout=15,
    )


def check(response, expected):
    if response.status_code != expected:
        raise RuntimeError(
            f"Expected HTTP {expected}, "
            f"received HTTP {response.status_code} "
            f"for {response.request.method} {response.url}"
        )


def login(username, password):
    response = send(
        "POST",
        f"{AUTH}/auth/login",
        body={
            "username": username,
            "password": password,
        },
    )

    check(response, 200)

    return response.json()["token"]


def logout(token):
    response = send(
        "POST",
        f"{AUTH}/auth/logout",
        token=token,
    )

    check(response, 204)


def register_body(index):
    username = f"{demo_username}_{index}"

    return {
        "username": username,
        "password": demo_password,
        "email": f"{username}@example.com",
    }


def book_body(index):
    # Generate a synthetic ISBN with a valid checksum.
    digits = f"978000{(isbn_base + index) % 1000000:06d}"

    checksum = (
        -sum(
            int(digit) * (1 if i % 2 == 0 else 3)
            for i, digit in enumerate(digits)
        )
    ) % 10

    return {
        "title": f"Latency Test {run_id} {index}",
        "authors": "Benchmark Author",
        "isbn": digits + str(checksum),
        "price_cents": 1895,
        "rental_price_cents": 599,
        "copies_available": 1000,
    }


def save_results():
    with open(output_file, "w", newline="") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=[
                "endpoint",
                "n",
                "mean_ms",
                "p95_ms",
                "max_ms",
                "pass",
            ],
        )

        writer.writeheader()
        writer.writerows(results)


def benchmark(
    name,
    method,
    url,
    expected=200,
    token=None,
    body=None,
    params=None,
    prepare_token=None,
    cleanup=None,
):
    times = []

    for i in range(N + WARMUP):

        # Preparation is excluded from measured latency.
        request_token = (
            prepare_token()
            if prepare_token
            else token
        )

        request_body = body(i) if callable(body) else body

        # Begin timing.
        start = time.perf_counter()

        response = send(
            method,
            url,
            token=request_token,
            body=request_body,
            params=params,
        )

        # End timing and convert seconds to milliseconds.
        elapsed = (time.perf_counter() - start) * 1000

        check(response, expected)

        # Exclude warm-up requests.
        if i >= WARMUP:
            times.append(elapsed)

        # Cleanup is also excluded from measured latency.
        if cleanup:
            cleanup(response)

    # Calculate statistics.
    mean = statistics.mean(times)

    sorted_times = sorted(times)

    p95 = sorted_times[
        math.ceil(0.95 * len(sorted_times)) - 1
    ]

    maximum = max(times)

    passed = "Y" if p95 < THRESHOLD else "N"

    results.append({
        "endpoint": name,
        "n": len(times),
        "mean_ms": round(mean, 2),
        "p95_ms": round(p95, 2),
        "max_ms": round(maximum, 2),
        "pass": passed,
    })

    print(
        f"{name:<32} "
        f"Mean: {mean:>8.2f} ms | "
        f"P95: {p95:>8.2f} ms | "
        f"Max: {maximum:>8.2f} ms | "
        f"Pass: {passed}"
    )

    # Save after each endpoint in case a later test fails.
    save_results()

    return response


def main():
    manager_username = input("Manager username: ")
    manager_password = getpass("Manager password: ")

    manager_token = login(
        manager_username,
        manager_password,
    )

    customer_token = None

    try:
        # Create a dedicated customer for benchmarking.
        response = send(
            "POST",
            f"{AUTH}/auth/register",
            body={
                "username": demo_username,
                "password": demo_password,
                "email": f"{demo_username}@example.com",
            },
        )

        check(response, 201)

        customer_token = login(
            demo_username,
            demo_password,
        )

        # Create two books for purchase and rental tests.
        response = send(
            "POST",
            f"{API}/manager/books",
            token=manager_token,
            body=book_body(100),
        )

        check(response, 201)
        book_id = response.json()["book_id"]

        response = send(
            "POST",
            f"{API}/manager/books",
            token=manager_token,
            body=book_body(101),
        )

        check(response, 201)
        rental_book_id = response.json()["book_id"]

        print("\nStarting benchmark...\n")

        # ------------------------------------------
        # User Service
        # ------------------------------------------

        benchmark(
            "5.1 User login",
            "POST",
            f"{AUTH}/auth/login",
            body={
                "username": demo_username,
                "password": demo_password,
            },
            cleanup=lambda r: logout(r.json()["token"]),
        )

        benchmark(
            "5.2 User logout",
            "POST",
            f"{AUTH}/auth/logout",
            expected=204,
            prepare_token=lambda: login(
                demo_username,
                demo_password,
            ),
        )

        benchmark(
            "5.3 User registration",
            "POST",
            f"{AUTH}/auth/register",
            expected=201,
            body=register_body,
        )

        benchmark(
            "5.4 Validate session",
            "GET",
            f"{AUTH}/auth/session",
            token=customer_token,
        )

        # ------------------------------------------
        # Book Service
        # ------------------------------------------

        benchmark(
            "5.5 Search books",
            "GET",
            f"{API}/books",
            params={"search": "Latency"},
        )

        benchmark(
            "5.6 Book details",
            "GET",
            f"{API}/books/{book_id}",
        )

        benchmark(
            "5.7 Retrieve reviews",
            "GET",
            f"{API}/books/{book_id}/reviews",
        )

        benchmark(
            "5.8 Submit review",
            "POST",
            f"{API}/books/{book_id}/reviews",
            token=customer_token,
            body={
                "rating": 5,
                "comment": "Benchmark review.",
            },
        )

        benchmark(
            "5.9 Top-rated books",
            "GET",
            f"{API}/books/top-rated",
        )

        # ------------------------------------------
        # Customer Order Service
        # ------------------------------------------

        response = benchmark(
            "5.10 Create order",
            "POST",
            f"{API}/orders",
            expected=201,
            token=customer_token,
            body={
                "items": [
                    {
                        "book_id": book_id,
                        "item_type": "buy",
                    },
                    {
                        "book_id": rental_book_id,
                        "item_type": "rent",
                    },
                ],
            },
        )

        order_id = response.json()["order_id"]

        benchmark(
            "5.11 Customer order",
            "GET",
            f"{API}/orders/{order_id}",
            token=customer_token,
        )

        benchmark(
            "5.12 Order history",
            "GET",
            f"{API}/orders/history",
            token=customer_token,
        )

        # ------------------------------------------
        # Manager Service
        # ------------------------------------------

        benchmark(
            "5.13 Manager authorization",
            "GET",
            f"{API}/manager/me",
            token=manager_token,
        )

        benchmark(
            "5.14 List orders",
            "GET",
            f"{API}/manager/orders",
            token=manager_token,
        )

        benchmark(
            "5.15 Manager order details",
            "GET",
            f"{API}/manager/orders/{order_id}",
            token=manager_token,
        )

        benchmark(
            "5.16 Update payment",
            "PATCH",
            f"{API}/manager/orders/{order_id}",
            token=manager_token,
            body=lambda i: {
                "payment_status": (
                    "paid" if i % 2 == 0 else "pending"
                ),
            },
        )

        benchmark(
            "5.17 Download bill",
            "GET",
            f"{API}/manager/orders/{order_id}/bill",
            token=manager_token,
        )

        benchmark(
            "5.18 List inventory",
            "GET",
            f"{API}/manager/books",
            token=manager_token,
        )

        benchmark(
            "5.19 Add book",
            "POST",
            f"{API}/manager/books",
            expected=201,
            token=manager_token,
            body=book_body,
        )

        benchmark(
            "5.20 Update book",
            "PATCH",
            f"{API}/manager/books/{book_id}",
            token=manager_token,
            body=lambda i: {
                "price_cents": 1895 + i,
            },
        )

        benchmark(
            "5.21 Sales analytics",
            "GET",
            f"{API}/manager/analytics",
            token=manager_token,
            params={
                "start": (
                    date.today() - timedelta(days=90)
                ).isoformat(),
                "end": date.today().isoformat(),
            },
        )

        print(f"\nResults saved to {output_file}")

    finally:
        # Remove benchmark sessions.
        if customer_token:
            logout(customer_token)

        logout(manager_token)


if __name__ == "__main__":
    main()