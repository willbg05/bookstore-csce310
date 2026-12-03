from pathlib import Path
from tempfile import NamedTemporaryFile

from flask import render_template


BILLS_DIR = Path(__file__).resolve().parents[3] / "bills"


def format_price(cents: int) -> str:
    return f"${cents // 100:,}.{cents % 100:02d}"


def generate_bill(order: dict) -> Path:
    # Create the bills directory if not already created
    BILLS_DIR.mkdir(parents=True, exist_ok=True)

    html = render_template(
        "bill.html",
        order=order,
        format_price=format_price,
    )

    file_path = BILLS_DIR / f"order_{order['order_id']}.html"

    # Write to a temporary file before publishing the completed bill.
    with NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        dir=BILLS_DIR,
        delete=False,
    ) as file:
        temp_path = Path(file.name)

    try:
        temp_path.write_text(html, encoding="utf-8")
        temp_path.replace(file_path)
    finally:
        temp_path.unlink(missing_ok=True)

    return file_path