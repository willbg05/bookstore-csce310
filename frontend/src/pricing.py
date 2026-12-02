import re
from decimal import Decimal


def display_price(cents: int | None) -> str:
    if cents is None:
        return "Price unavailable"

    dollars, remainder = divmod(cents, 100)
    return f"${dollars}.{remainder:02d}"


def parse_max_price(value: str) -> int | None:
    value = value.strip()
    if not value:
        return None

    # Accept $ amts like 12, 12.9, 12.99, .99
    if not re.fullmatch(r"(?:[0-9]{1,17}(?:\.[0-9]{0,2})?|\.[0-9]{1,2})", value):
        raise ValueError("Enter a nonnegative price in dollars, such as 12.99.")

    cents = int(Decimal(value) * 100)
    if cents > 2**63 - 1:
        raise ValueError("Price exceeds the supported range.")

    return cents