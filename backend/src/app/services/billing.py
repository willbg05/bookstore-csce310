from pathlib import Path
from tempfile import NamedTemporaryFile
import logging
import os
import smtplib
import ssl

from concurrent.futures import ThreadPoolExecutor
from email.message import EmailMessage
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


_email_executor = ThreadPoolExecutor(
    max_workers=2,
    thread_name_prefix="bill-email",
)

def email_bill(email: str, bill_path: Path, order_id: int):
    message = EmailMessage()

    message["From"] = os.environ["SMTP_FROM"]
    message["To"] = email
    message["Subject"] = f"BookBag order #{order_id}"

    message.set_content(
        "Thank you for your order. Your bill is attached."
    )

    message.add_attachment(
        bill_path.read_bytes(),
        maintype="text",
        subtype="html",
        filename=bill_path.name,
    )

    context = ssl.create_default_context()

    host = os.environ["SMTP_HOST"]
    security = os.getenv("SMTP_SECURITY", "ssl").lower()

    if security not in ("ssl", "starttls"):
        raise ValueError("SMTP_SECURITY must be ssl or starttls")

    port = int(
        os.getenv(
            "SMTP_PORT",
            "465" if security == "ssl" else "587",
        )
    )

    if security == "ssl":
        with smtplib.SMTP_SSL(
            host,
            port,
            timeout=10,
            context=context,
        ) as server:

            server.login(
                os.environ["SMTP_USER"],
                os.environ["SMTP_PASSWORD"],
            )

            server.send_message(message)

    else:
        with smtplib.SMTP(host, port, timeout=10) as server:
            server.starttls(context=context)

            server.login(
                os.environ["SMTP_USER"],
                os.environ["SMTP_PASSWORD"],
            )

            server.send_message(message)
            
def _deliver_bill(email, bill_path, order_id):
    try:
        email_bill(email, bill_path, order_id)

    except Exception:
        logging.getLogger(__name__).exception(
            "Could not email bill for order %s",
            order_id,
        )

    else:
        logging.getLogger(__name__).info(
            "Emailed bill for order %s",
            order_id,
        )


def queue_bill_email(email, bill_path, order_id):
    _email_executor.submit(
        _deliver_bill,
        email,
        bill_path,
        order_id,
    )