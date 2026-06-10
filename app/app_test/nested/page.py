import time
from pynext import div, h1, p

def getServerSideProps(context):
    # Simulate a slow database query or remote API call
    time.sleep(1.5)
    return {"props": {}}

def Page():
    """Page component for /app_test/nested route."""
    return div(
        h1("Deeply Nested Page Content", style="color: #fca5a5; font-size: 2rem; margin-top: 0;"),
        p("This page is served from app/app_test/nested/page.py. It is wrapped by BOTH the nested layout and the root layout!", style="color: #cbd5e1; font-size: 1.1rem; line-height: 1.6;")
    )
