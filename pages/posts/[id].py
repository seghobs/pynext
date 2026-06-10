from pynext.html import div, h1, h2, h3, p, button, a, section, span

def get_static_paths():
    """
    Returns a list of dynamic parameters to pre-render during the build step.
    """
    return {
        "paths": [
            {"params": {"id": "1"}},
            {"params": {"id": "42"}},
            {"params": {"id": "100"}},
        ]
    }

def get_static_props(context):
    """
    Fetches details for the specified dynamic post ID.
    Supports both dev SSR and prod pre-rendered SSG.
    """
    post_id = context["params"]["id"]
    
    # Mock data store
    mock_posts = {
        "1": {
            "title": "Welcome to PyNext",
            "content": "This page is compiled statically! PyNext matches the [id] pattern inside the pages/posts/ directory, parses dynamic parameters, and pre-renders static HTML."
        },
        "42": {
            "title": "The Meaning of Python Full-Stack",
            "content": "Why choose? By rendering your React-like components on the server in Python, you preserve SEO, benefit from standard Python ecosystems, and speed up load times."
        },
        "100": {
            "title": "Zero Server Cost Hosting",
            "content": "Because PyNext supports Static Site Generation (SSG), you can build your pages and deploy them onto CDN hosts like GitHub Pages, Netlify, or AWS S3 for free!"
        }
    }
    
    post = mock_posts.get(
        post_id, 
        {
            "title": f"Dynamic Page - Post #{post_id}",
            "content": f"You loaded this post dynamically! This post (ID: {post_id}) is rendered using the custom routing parameters parsed from the URL path."
        }
    )
    
    return {
        "props": {
            "post_id": post_id,
            "title": post["title"],
            "content": post["content"]
        }
    }

def Page(post_id: str, title: str, content: str):
    """
    Dynamic page UI component.
    """
    return div(
        section(
            div(f"Post ID: {post_id}", className="badge"),
            h1(title, className="hero-title", style="margin-top: 1rem;"),
            p(content, className="hero-subtitle"),
            className="hero"
        ),
        div(
            div(
                h3("Dynamic Route Navigation", className="card-title"),
                p("Toggle between pre-defined SSG paths or try a dynamic ID to test SSR fallback routing:", className="card-text"),
                div(
                    a(button("Post 1", className="btn btn-secondary btn-sm"), href="/posts/1"),
                    a(button("Post 42", className="btn btn-secondary btn-sm"), href="/posts/42"),
                    a(button("Post 100", className="btn btn-secondary btn-sm"), href="/posts/100"),
                    a(button("Custom ID (SSR)", className="btn btn-primary btn-sm"), href="/posts/hello-world"),
                    style="display: flex; gap: 0.75rem; flex-wrap: wrap; margin-top: 1rem;"
                ),
                className="card"
            ),
            className="grid"
        ),
        div(
            a(button("← Back Home", className="btn btn-secondary"), href="/"),
            style="text-align: center; margin-top: 3rem;"
        ),
        className="container"
    )
