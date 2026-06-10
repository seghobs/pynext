from pynext import div, h1, h2, p, button, a, span, input, useState

BLOG_POSTS = [
    {
        "slug": "getting-started-with-python",
        "title": "Getting Started with Modern Python",
        "summary": "Python has evolved rapidly. Learn the latest features, type hint best practices, and project setups for 2026.",
        "date": "June 10, 2026",
        "category": "Programming",
        "read_time": "5 min read"
    },
    {
        "slug": "server-side-rendering-explained",
        "title": "Why Server-Side Rendering (SSR) is the Future",
        "summary": "Understand the differences between SSR, SSG, and client-side hydration, and why server-side execution is staging a major comeback.",
        "date": "June 8, 2026",
        "category": "Web Dev",
        "read_time": "7 min read"
    },
    {
        "slug": "building-lightweight-frameworks",
        "title": "Building a Lightweight Next.js Clone in Python",
        "summary": "A deep dive into routing mechanics, HTML element serialization, and how PyNext handles reactive state mapping.",
        "date": "May 29, 2026",
        "category": "Architecture",
        "read_time": "10 min read"
    }
]

def get_static_props(context):
    return {
        "props": {
            "posts": BLOG_POSTS
        }
    }

def Page(posts):
    # Setup client-side reactivity for live post filtering (Alpine.js integration)
    search_query, search_data = useState("searchQuery", "")

    post_cards = []
    for post in posts:
        post_cards.append(
            div(
                div(
                    span(post["category"], style="background: rgba(168, 85, 247, 0.15); color: #c084fc; padding: 4px 10px; border-radius: 9999px; font-size: 0.75rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.05em;"),
                    span(post["read_time"], style="color: #94a3b8; font-size: 0.8rem;"),
                    style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;"
                ),
                h2(post["title"], style="color: #f8fafc; font-size: 1.35rem; margin: 0 0 10px 0; font-weight: 700; transition: color 0.2s;"),
                p(post["summary"], style="color: #94a3b8; font-size: 0.95rem; line-height: 1.5; margin: 0 0 20px 0; flex-grow: 1;"),
                div(
                    span(post["date"], style="color: #64748b; font-size: 0.8rem;"),
                    a(
                        button("Read Post →", style="background: transparent; border: none; color: #a855f7; font-weight: 600; font-size: 0.9rem; cursor: pointer; display: flex; align-items: center; gap: 5px; padding: 0; transition: transform 0.2s;"),
                        href=f"/blog/{post['slug']}"
                    ),
                    style="display: flex; justify-content: space-between; align-items: center; border-top: 1px solid rgba(255, 255, 255, 0.05); padding-top: 15px;"
                ),
                # Alpine.js expression to dynamically hide card if it doesn't match search input
                x_show=f"'{post['title'].lower()}'.includes(searchQuery.toLowerCase()) || '{post['summary'].lower()}'.includes(searchQuery.toLowerCase())",
                style="background: rgba(15, 23, 42, 0.6); border: 1px solid rgba(255, 255, 255, 0.05); border-radius: 12px; padding: 24px; display: flex; flex-direction: column; box-shadow: 0 4px 20px rgba(0,0,0,0.2); transition: transform 0.2s, border-color 0.2s; cursor: pointer;"
            )
        )

    return div(
        # Blog Hero Section
        div(
            h1("PyNext Tech Blog", style="font-size: 2.8rem; font-weight: 800; color: #f8fafc; margin: 0 0 10px 0; background: linear-gradient(135deg, #a855f7, #60a5fa); -webkit-background-clip: text; -webkit-text-fill-color: transparent; text-align: center;"),
            p("Exploring developer experience, lightweight framework systems, and rapid Python web rendering.", style="color: #94a3b8; font-size: 1.15rem; text-align: center; margin: 0; max-width: 600px; margin-inline: auto;"),
            style="padding: 60px 20px 40px 20px;"
        ),
        
        # Search & Filter area (Reactive)
        div(
            div(
                span("🔍", style="position: absolute; left: 16px; top: 50%; transform: translateY(-50%); font-size: 1.1rem;"),
                input(
                    type="text",
                    placeholder="Search posts by title or content keywords...",
                    style="width: 100%; padding: 14px 20px 14px 46px; background: rgba(30, 41, 59, 0.5); border: 1px solid rgba(255, 255, 255, 0.1); border-radius: 10px; color: #f8fafc; font-size: 1rem; outline: none; transition: border-color 0.2s, box-shadow 0.2s;",
                    **search_query.model
                ),
                style="position: relative; max-width: 600px; margin: 0 auto 50px auto; width: 100%;"
            ),
            **search_data
        ),
        
        # Post Cards Grid
        div(
            *post_cards,
            style="display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 30px; max-width: 1100px; margin: 0 auto;"
        ),
        
        # Bottom Navigation link
        div(
            a(
                button("← Back to Main App", style="background: rgba(255, 255, 255, 0.05); border: 1px solid rgba(255, 255, 255, 0.1); color: #cbd5e1; padding: 12px 24px; border-radius: 8px; font-weight: 600; cursor: pointer; transition: background 0.2s;"),
                href="/"
            ),
            style="text-align: center; margin-top: 60px;"
        ),
        
        style="padding: 20px 40px; min-height: 100vh; background: #070a13; font-family: system-ui, sans-serif;"
    )
