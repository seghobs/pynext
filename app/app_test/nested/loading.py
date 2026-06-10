from pynext import div, span, p

def Loading():
    """Suspense streaming placeholder component for nested routes."""
    return div(
        div(
            span("⚡", style="font-size: 1.8rem; display: inline-block; margin-right: 12px; color: #fbbf24;"),
            p("PyNext HTML Streaming & Suspense resolving data...", style="color: #cbd5e1; font-weight: 500; margin: 0; display: inline-block;"),
            style="display: flex; align-items: center; justify-content: center; padding: 20px; background: rgba(236, 72, 153, 0.05); border: 2px dashed #ec4899; border-radius: 8px; margin: 20px 0;"
        )
    )
