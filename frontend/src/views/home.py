import reflex as rx


def home_page() -> rx.Component:
    return rx.container(
        rx.vstack(
            rx.heading(
                "Find your next great read.",
                font_family="Georgia, serif",
                font_size=["36px", "48px", "64px"],
                color="#244b3d",
                max_width="750px",
                line_height="1.15",
            ),

            rx.text(
                "Explore the catalog, discover new books, "
                "and purchase or rent your favorites.",
                font_size="18px",
                color="#667069",
                max_width="560px",
            ),

            rx.link(
                "Browse books",
                href="/books",
                class_name="primary-link",
            ),

            align="start",
            spacing="6",
            padding_y="100px",
        ),

        size="4",
    )