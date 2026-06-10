from pynext import div, h1, p

def Page():
    """Page component for /app_test route."""
    return div(
        h1("App Router Works!", style="color: #a855f7; font-size: 2.5rem; margin-top: 0;"),
        p("This page is served from app/app_test/page.py and wrapped automatically in app/layout.py.", style="color: #cbd5e1; font-size: 1.15rem; line-height: 1.6;")
    )
