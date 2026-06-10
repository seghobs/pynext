from pynext import div, h2, p

def Layout(children, analytics=None):
    """Nested Layout for /app_test/nested with Parallel Route slots support."""
    return div(
        div(
            h2("Nested Layout Wrapper", style="color: #ec4899; margin-top: 0; font-size: 1.5rem;"),
            p("This banner and border are added by app/app_test/nested/layout.py.", style="color: #fca5a5; margin: 0; font-size: 0.95rem;"),
            style="border: 2px dashed #ec4899; padding: 20px; border-radius: 10px; margin-bottom: 30px; background: rgba(236, 72, 153, 0.04);"
        ),
        div(children),
        analytics if analytics else None
    )
