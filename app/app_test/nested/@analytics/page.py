from pynext import div, h3, p, Head, GoogleFont

def Page():
    """Parallel Analytics Slot Page for nested layout."""
    return div(
        Head(
            # Dynamically load and cache the Playfair Display font locally
            GoogleFont("Playfair Display", weights=[400, 700])
        ),
        h3("📊 Parallel Analytics Panel", style="font-family: 'Playfair Display', serif; color: #60a5fa; margin-top: 0; font-size: 1.3rem; font-weight: 700;"),
        p("Real-time telemetry loaded via PyNext parallel routes slot mapping.", style="color: #94a3b8; margin: 5px 0 0 0; font-size: 0.9rem;"),
        style="background: rgba(59, 130, 246, 0.05); border: 2px solid #3b82f6; border-radius: 8px; padding: 20px; margin-top: 20px;"
    )
