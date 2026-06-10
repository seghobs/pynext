from pynext import div, h1, h2, h3, p, button, a, span, textarea, input, useState, Head, Element

BLOG_POSTS_DETAIL = {
    "getting-started-with-python": {
        "title": "Getting Started with Modern Python",
        "category": "Programming",
        "date": "June 10, 2026",
        "read_time": "5 min read",
        "content": "Python is one of the most popular programming languages today. With recent releases like Python 3.12, the language has introduced pattern matching, typing upgrades, and performance enhancements. This guide covers how to write clean, type-safe Python code using type hints, set up poetry packaging, and leverage standard libraries."
    },
    "server-side-rendering-explained": {
        "title": "Why Server-Side Rendering (SSR) is the Future",
        "category": "Web Dev",
        "date": "June 8, 2026",
        "read_time": "7 min read",
        "content": "For years, Single Page Applications (SPAs) ruled the web dev landscape. However, client-side heavy frameworks introduce performance costs (hydration latency, massive bundle sizes, and SEO issues). Server-Side Rendering solves this by running UI generation on the server close to database resources, returning ready-to-display HTML instantly."
    },
    "building-lightweight-frameworks": {
        "title": "Building a Lightweight Next.js Clone in Python",
        "category": "Architecture",
        "date": "May 29, 2026",
        "read_time": "10 min read",
        "content": "Creating a web framework is a fantastic exercise in systems design. We explore the implementation details of PyNext: file-based directory scanning in routing.py, compiling static index points in builder.py, and managing background regeneration threads."
    }
}

def get_static_paths():
    return {
        "paths": [
            {"params": {"slug": "getting-started-with-python"}},
            {"params": {"slug": "server-side-rendering-explained"}},
            {"params": {"slug": "building-lightweight-frameworks"}},
        ]
    }

def get_static_props(context):
    slug = context["params"]["slug"]
    post = BLOG_POSTS_DETAIL.get(slug, {
        "title": "Not Found",
        "category": "Error",
        "date": "N/A",
        "read_time": "N/A",
        "content": "Post content not found."
    })
    return {
        "props": {
            "slug": slug,
            "title": post["title"],
            "category": post["category"],
            "date": post["date"],
            "read_time": post["read_time"],
            "content": post["content"]
        }
    }

def Page(slug, title, category, date, read_time, content):
    # Setup client-side comments array and text fields using PyNext useState (Alpine.js)
    comments, comments_data = useState("commentState", {
        "list": [
            {"name": "Alice", "text": "Very clean explanation, Python type hints are crucial!"},
            {"name": "DevGuy", "text": "Can't wait to try PyNext for my next micro-frontend project."}
        ],
        "nameInput": "",
        "textInput": ""
    })

    return div(
        Head(
            # Page-specific SEO titles
            Element("title", f"{title} - PyNext Blog")
        ),
        
        # Main Detail Container
        div(
            # Header
            div(
                a(button("← Back to Blog", style="background: transparent; border: none; color: #a855f7; cursor: pointer; font-size: 0.95rem; font-weight: 600; padding: 0; display: inline-flex; align-items: center;"), href="/blog"),
                style="margin-bottom: 25px;"
            ),
            
            # Post Metadata Header
            div(
                span(category, style="background: rgba(168, 85, 247, 0.15); color: #c084fc; padding: 4px 12px; border-radius: 9999px; font-size: 0.8rem; font-weight: 600; text-transform: uppercase; margin-bottom: 15px; display: inline-block;"),
                h1(title, style="font-size: 2.6rem; font-weight: 800; color: #f8fafc; margin: 0 0 15px 0; line-height: 1.25;"),
                div(
                    span(date, style="color: #64748b; font-size: 0.9rem; margin-right: 20px;"),
                    span(read_time, style="color: #64748b; font-size: 0.9rem;"),
                    style="display: flex; align-items: center; border-bottom: 1px solid rgba(255,255,255,0.06); padding-bottom: 25px; margin-bottom: 35px;"
                )
            ),
            
            # Rich Content
            div(
                p(content, style="font-size: 1.15rem; line-height: 1.8; color: #cbd5e1; margin-bottom: 30px; white-space: pre-wrap;"),
                style="font-family: Georgia, serif;"
            ),
            
            # Interactive Comment Section (Alpine.js State)
            div(
                h2("Comments", style="color: #f8fafc; font-size: 1.5rem; font-weight: 700; margin: 0 0 20px 0; border-top: 1px solid rgba(255,255,255,0.06); padding-top: 40px;"),
                
                # Comments List using Alpine.js loop
                div(
                    div(
                        # Template iteration using standard x-for
                        div(
                            span(x_text="c.name", style="color: #c084fc; font-weight: 600; font-size: 0.95rem; display: block; margin-bottom: 4px;"),
                            p(x_text="c.text", style="color: #94a3b8; font-size: 0.95rem; margin: 0; line-height: 1.5;"),
                            style="background: rgba(30, 41, 59, 0.4); border: 1px solid rgba(255, 255, 255, 0.04); border-radius: 8px; padding: 16px; margin-bottom: 12px;"
                        ),
                        x_for="c in commentState.list"
                    ),
                    style="margin-bottom: 30px;"
                ),
                
                # New Comment Form
                div(
                    h3("Leave a comment", style="color: #f8fafc; font-size: 1.15rem; margin: 0 0 15px 0;"),
                    div(
                        input(
                            type="text",
                            placeholder="Your Name",
                            style="width: 100%; max-width: 250px; padding: 10px 14px; background: rgba(30, 41, 59, 0.5); border: 1px solid rgba(255,255,255,0.1); border-radius: 6px; color: #f8fafc; font-size: 0.9rem; outline: none; margin-bottom: 12px; display: block;",
                            x_model="commentState.nameInput"
                        ),
                        textarea(
                            placeholder="Add to the discussion...",
                            style="width: 100%; height: 100px; padding: 12px 14px; background: rgba(30, 41, 59, 0.5); border: 1px solid rgba(255,255,255,0.1); border-radius: 6px; color: #f8fafc; font-size: 0.9rem; outline: none; resize: none; margin-bottom: 15px; display: block;"            ,
                            x_model="commentState.textInput"
                        ),
                        # Onclick event modifies Alpine.js commentState data object reactively
                        button(
                            "Submit Comment",
                            type="button",
                            onclick="if (commentState.nameInput && commentState.textInput) { commentState.list.push({name: commentState.nameInput, text: commentState.textInput}); commentState.nameInput = ''; commentState.textInput = ''; }",
                            style="background: #a855f7; border: none; color: #ffffff; padding: 10px 20px; border-radius: 6px; font-weight: 600; cursor: pointer; transition: background 0.2s;"
                        )
                    )
                ),
                **comments_data
            ),
            
            style="max-width: 800px; margin: 0 auto; background: rgba(15, 23, 42, 0.4); border: 1px solid rgba(255,255,255,0.05); padding: 40px; border-radius: 16px; box-shadow: 0 10px 30px rgba(0,0,0,0.3);"
        ),
        
        style="padding: 60px 20px; min-height: 100vh; background: #070a13; font-family: system-ui, sans-serif;"
    )
