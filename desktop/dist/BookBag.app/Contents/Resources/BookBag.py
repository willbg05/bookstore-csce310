import os
from pathlib import Path

import webview


APP_URL = os.getenv(
    "BOOKBAG_URL",
    "http://localhost:3000",
)


def main():
    storage = (
        Path.home()
        / "Library"
        / "Application Support"
        / "BookBag"
    )

    storage.mkdir(parents=True, exist_ok=True)

    webview.settings["ALLOW_DOWNLOADS"] = True

    webview.create_window(
        title="BookBag.py",
        url=APP_URL,
        width=1280,
        height=850,
        min_size=(900, 650),
    )

    webview.start(
        private_mode=False,
        storage_path=str(storage),
    )


if __name__ == "__main__":
    main()