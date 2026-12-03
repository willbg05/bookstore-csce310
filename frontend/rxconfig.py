import reflex as rx

config = rx.Config(
    app_name="src",
    app_module_import="src.main",
    frontend_port=3000,
    backend_port=8000,
    api_url="http://localhost:8000",
)