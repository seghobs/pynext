def redirects():
    """
    Define redirects mapping.
    Format: {"source": "/old-path", "destination": "/new-path", "permanent": True/False}
    """
    return [
        {
            "source": "/old-about",
            "destination": "/about",
            "permanent": False
        }
    ]

def rewrites():
    """
    Define URL rewrites mapping.
    Format: {"source": "/rewritten-path", "destination": "/target-path"}
    """
    return [
        {
            "source": "/docs-rewrite/:slug",
            "destination": "/docs/:slug"
        }
    ]

def i18n():
    """
    Define standard i18n translation configuration.
    """
    return {
        "locales": ["en", "tr"],
        "default_locale": "en"
    }

