from pynext.html import div, h1, h2, h3, p, button, a, section, svg, path, Head, meta, Element

def IconCode():
    return svg(
        path(d="M16 18l6-6-6-6M8 6L2 12l6 6", stroke="currentColor", stroke_width="2", stroke_linecap="round", stroke_linejoin="round"),
        view_box="0 0 24 24", fill="none", style="width: 26px; height: 26px; color: var(--color-accent);"
    )

def IconRoute():
    return svg(
        path(d="M9 17a2 2 0 11-4 0 2 2 0 014 0zM19 7a2 2 0 11-4 0 2 2 0 014 0zM9 17h6l4-10", stroke="currentColor", stroke_width="2", stroke_linecap="round", stroke_linejoin="round"),
        view_box="0 0 24 24", fill="none", style="width: 26px; height: 26px; color: var(--color-accent);"
    )

def IconSpeed():
    return svg(
        path(d="M13 10V3L4 14h7v7l9-11h-7z", stroke="currentColor", stroke_width="2", stroke_linecap="round", stroke_linejoin="round"),
        view_box="0 0 24 24", fill="none", style="width: 26px; height: 26px; color: var(--color-accent);"
    )

def IconFire():
    return svg(
        path(d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0zM15 11a3 3 0 11-6 0 3 3 0 016 0z", stroke="currentColor", stroke_width="2", stroke_linecap="round", stroke_linejoin="round"),
        view_box="0 0 24 24", fill="none", style="width: 26px; height: 26px; color: var(--color-accent);"
    )

def get_icon(name: str):
    icons = {
        "code": IconCode,
        "route": IconRoute,
        "speed": IconSpeed,
        "fire": IconFire
    }
    return icons.get(name, IconCode)()

def get_static_props(context):
    """
    SSG props builder. Executed at compile time.
    Provides structured data for the features grid.
    """
    return {
        "props": {
            "title": "About PyNext",
            "subtitle": "Discover the engineering behind Python's most sophisticated full-stack architecture.",
            "features": [
                {
                    "title": "React-like Components",
                    "description": "Compose layout trees cleanly in pure Python using functional tag builders. Supports nested layouts, conditional items, and standard attributes.",
                    "icon": "code"
                },
                {
                    "title": "File-based Routing",
                    "description": "Zero router configuration. Maps folder structure under pages/ directly to URL paths. Supports static, nested, and dynamic params.",
                    "icon": "route"
                },
                {
                    "title": "Hybrid SSR & SSG",
                    "description": "Dynamically render on every HTTP request or statically compile your entire application into flat HTML files for zero-cost hosting.",
                    "icon": "speed"
                },
                {
                    "title": "Hot Reload (HMR)",
                    "description": "Built-in filesystem thread monitors folder modifications and pushes instant page updates to browsers using native Server-Sent Events.",
                    "icon": "fire"
                }
            ]
        }
    }

def Page(title: str, subtitle: str, features: list):
    """
    Modern glassmorphic UI layout for the about page.
    """
    return div(
        # Dynamic SEO & Head Tags
        Head(
            Element("title", "Hakkında - PyNext Framework Architecture"),
            meta(name="description", content="PyNext framework, Next.js Pages Router in Python. Dynamic head works!"),
            meta(name="keywords", content="Python, Next.js, PyNext, SSR, SSG")
        ),
        # Radial background gradient decoration
        div(style="position: absolute; top: 120px; left: 50%; transform: translateX(-50%); width: 500px; height: 500px; background: radial-gradient(circle, rgba(99, 102, 241, 0.12) 0%, transparent 70%); z-index: -1; pointer-events: none;"),
        
        # Hero Header
        section(
            div("Framework Architecture", style="color: var(--color-accent); font-weight: 700; font-size: 0.85rem; letter-spacing: 0.2em; margin-bottom: 0.75rem; text-transform: uppercase;"),
            h1(title, className="hero-title", style="font-size: 4rem; letter-spacing: -0.03em; background: linear-gradient(135deg, #ffffff 30%, #818cf8 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;"),
            p(subtitle, className="hero-subtitle", style="font-size: 1.25rem; max-width: 680px; margin: 1.25rem auto; color: var(--text-secondary); font-weight: 300;"),
            className="hero",
            style="padding: 4.5rem 0 3.5rem 0;"
        ),
        
        # Main Features Grid
        div(
            # Hero Card
            div(
                h2("Pure Python, Zero Configurations", style="font-size: 2.2rem; font-weight: 700; margin-bottom: 1.25rem; background: linear-gradient(135deg, #ffffff 40%, #06b6d4 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;"),
                p("PyNext scans the pages/ folder dynamically. Every python script representing a route is loaded and its Page component is rendered as HTML. In development mode, the server monitors file updates and pushes reloads. In production mode, pages can be compiled to flat HTML files using the PyNext static compiler.", style="font-size: 1.05rem; line-height: 1.7; color: var(--text-secondary); margin-bottom: 2.25rem;"),
                div(
                    a(button("← Back to Home", className="btn btn-secondary", style="padding: 0.85rem 1.75rem; border-radius: 10px; font-weight: 600;"), href="/"),
                    style="margin-top: 0.5rem;"
                ),
                className="card",
                style="grid-column: span 2; display: flex; flex-direction: column; justify-content: center; background: rgba(15, 23, 42, 0.4); border: 1px solid rgba(255, 255, 255, 0.05); padding: 3rem; border-radius: 24px;"
            ),
            
            # Sub-features grid
            *[div(
                div(
                    # Icon box
                    div(get_icon(feat["icon"]), style="width: 52px; height: 52px; border-radius: 12px; background: rgba(6, 182, 212, 0.06); display: flex; align-items: center; justify-content: center; border: 1px solid rgba(6, 182, 212, 0.12); margin-bottom: 1.5rem;"),
                    h3(feat["title"], style="font-size: 1.3rem; font-weight: 600; color: var(--text-primary); margin-bottom: 0.75rem;"),
                    p(feat["description"], style="font-size: 0.95rem; line-height: 1.6; color: var(--text-secondary); margin: 0;"),
                    style="display: flex; flex-direction: column; justify-content: flex-start;"
                ),
                className="card",
                style="border-radius: 20px; background: rgba(17, 25, 40, 0.4); border: 1px solid rgba(255, 255, 255, 0.06); padding: 2rem; display: flex; flex-direction: column;"
            ) for feat in features],
            
            className="grid",
            style="grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 2rem; margin-top: 1.5rem;"
        ),
        
        className="container"
    )
