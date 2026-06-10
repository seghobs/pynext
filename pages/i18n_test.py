from pynext import div, h1, p, Link, Head, title

def Page(locale, locales, defaultLocale):
    """Page component displaying current locale information."""
    greeting = "Hello! Welcome to PyNext i18n." if locale == "en" else "Merhaba! PyNext i18n'e hoş geldiniz."
    return div(
        Head(
            title(f"i18n Test ({locale}) - PyNext")
        ),
        h1(greeting, style="color: #38bdf8; font-size: 2.5rem; margin-top: 0;"),
        div(
            p(f"Current Locale: {locale}", style="color: #f472b6; font-weight: bold; font-family: monospace; font-size: 1.2rem;"),
            p(f"Default Locale: {defaultLocale}"),
            p(f"All Configured Locales: {', '.join(locales)}"),
            style="background: #1e293b; padding: 20px 30px; border-radius: 8px; border: 1px solid #475569; display: inline-block; text-align: left; margin: 20px 0;"
        ),
        div(
            Link("English version (/en/i18n_test)", href="/en/i18n_test", style="margin-right: 20px; color: #38bdf8; text-decoration: none; font-weight: 600;"),
            Link("Turkish version (/tr/i18n_test)", href="/tr/i18n_test", style="color: #38bdf8; text-decoration: none; font-weight: 600;"),
            style="margin-top: 20px;"
        ),
        style="padding: 40px; text-align: center; font-family: system-ui; background: #0f172a; color: #e2e8f0; min-height: 80vh;"
    )

def get_server_side_props(context):
    """Returns locale information to the Page component via SSR props."""
    return {
        "props": {
            "locale": context["locale"],
            "locales": context["locales"],
            "defaultLocale": context["defaultLocale"]
        }
    }
