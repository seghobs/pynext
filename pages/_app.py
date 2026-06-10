from pynext.html import div, nav, ul, li, a, footer, p, span, main, Link

def Header():
    return nav(
        div(
            Link(
                span("Py"), "Next",
                className="nav-logo", href="/"
            ),
            ul(
                li(Link("Home", href="/", className="nav-link")),
                li(Link("About", href="/about", className="nav-link")),
                li(Link("Docs (Catch-all)", href="/docs/guide/routing/catch-all", className="nav-link")),
                li(Link("Dynamic Route", href="/posts/42", className="nav-link")),
                li(a("Stats API", href="/api/stats", className="nav-link", target="_blank")),
                className="nav-links"
            ),
            className="nav-container"
        ),
        className="navbar"
    )

def Footer():
    return footer(
        div(
            p("© 2026 PyNext Framework. High-Fidelity Full-Stack Python Framework.", className="footer-text"),
            className="container"
        ),
        className="footer"
    )

def App(Component, pageProps):
    """
    Global layout wrapper for every page in PyNext.
    Equivalent to pages/_app.js in Next.js.
    """
    return div(
        Header(),
        main(
            Component(**pageProps),
        ),
        Footer(),
        className="app-layout"
    )
