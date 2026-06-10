from pynext.html import html, head, body, meta, link, title, div, script

def Document(page_content: str, hmr_script: str = ""):
    """
    Customizes the top-level HTML document structure.
    Equivalent to pages/_document.js in Next.js.
    """
    return html(
        head(
            meta(charset="utf-8"),
            meta(name="viewport", content="width=device-width, initial-scale=1.0"),
            title("PyNext - The Next.js for Python"),
            link(rel="stylesheet", href="/global.css"),
            # Fonts import
            link(rel="preconnect", href="https://fonts.googleapis.com"),
            link(rel="preconnect", href="https://fonts.gstatic.com", crossOrigin="true"),
            link(href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap", rel="stylesheet"),
        ),
        body(
            div(page_content, id="__pynext"),
            # Only injected in development mode for live reload
            script(hmr_script) if hmr_script else None
        ),
        lang="en"
    )
