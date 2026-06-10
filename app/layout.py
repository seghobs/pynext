from pynext import div, h1, p, Link, head, body, html, meta, title

def Layout(children):
    """Root Layout for App Router."""
    return html(
        head(
            meta(charset="utf-8"),
            meta(name="viewport", content="width=device-width, initial-scale=1.0"),
            title("App Router Root Layout - PyNext"),
        ),
        body(
            div(
                # Shared Header Navigation
                div(
                    Link("App Test Root", href="/app_test", style="margin-right: 20px; color: #a855f7; text-decoration: none; font-weight: 600;"),
                    Link("Nested Page", href="/app_test/nested", style="color: #c084fc; text-decoration: none; font-weight: 600;"),
                    Link("CSS Modules", href="/css_test", style="margin-left: 20px; color: #cbd5e1; text-decoration: none; font-weight: 600;"),
                    Link("Default Home", href="/", style="margin-left: 20px; color: #94a3b8; text-decoration: none; font-weight: 600;"),
                    style="background: #111827; padding: 20px 40px; border-bottom: 2px solid #a855f7; display: flex; align-items: center;"
                ),
                # Children content is injected here
                div(children, style="padding: 40px;"),
                style="min-height: 100vh; background: #030712; color: #f9fafb; font-family: system-ui, -apple-system, sans-serif; margin: 0;"
            )
        )
    )
