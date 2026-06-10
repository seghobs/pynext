from pynext import div, h1, h3, p, Link, ul, li

def get_server_side_props(context):
    # Retrieve the catch-all parameter slug list
    slug = context["params"].get("slug", [])
    return {
        "props": {
            "slug": slug
        }
    }

def Page(slug):
    slug_items = [li(f"Segment: {item}") for item in slug]
    return div(
        h1("Catch-All Documentation Dynamic Page"),
        p(f"Resolved slug: {' / '.join(slug)}"),
        h3("Resolved Path Segments List:"),
        ul(*slug_items),
        div(
            Link("Back to Home", href="/", className="btn btn-secondary"),
            style="margin-top: 2rem;"
        ),
        className="container"
    )
