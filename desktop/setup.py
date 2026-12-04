from setuptools import setup


setup(
    name="BookBag",

    app=["BookBag.py"],

    options={
        "py2app": {
            "argv_emulation": False,

            "includes": [
                "WebKit",
                "Foundation",
                "webview",
            ],
            
            "excludes": [
                "tkinter",
                "_tkinter",
            ],

            "plist": {
                "CFBundleName": "BookBag",
                "CFBundleDisplayName": "BookBag",
                "CFBundleIdentifier": "com.bookbag.desktop",
                "CFBundleShortVersionString": "1.0.0",
            },
        },
    },
)