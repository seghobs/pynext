import platform
import os
import sys
import time
from datetime import datetime

from pynext.html import div, h1, h2, h3, p, button, a, section, table, tr, td, span, Link

# Record server load timestamp
LOAD_TIME = time.time()

def get_server_side_props(context):
    """
    SSR props loader. Executes on the server for every page request.
    Collects runtime specs to feed into the home component.
    """
    uptime_seconds = int(time.time() - LOAD_TIME)
    uptime_str = f"{uptime_seconds}s"
    if uptime_seconds >= 60:
        uptime_str = f"{uptime_seconds // 60}m {uptime_seconds % 60}s"

    return {
        "props": {
            "python_version": sys.version.split()[0],
            "os_name": platform.system() + " " + platform.release(),
            "cpu_count": os.cpu_count() or 1,
            "server_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "uptime": uptime_str,
            "request_method": context["req"].method
        }
    }

def Page(python_version: str, os_name: str, cpu_count: int, server_time: str, uptime: str, request_method: str):
    """
    React-like UI component for the home page.
    """
    return div(
        # Hero section
        section(
            h1("Full-Stack Python with PyNext", className="hero-title"),
            p("A modern full-stack web framework featuring file-based routing, SSR/SSG, API routes, and Hot Reload.", className="hero-subtitle"),
            div(
                Link(button("Read Docs", className="btn btn-primary"), href="/about"),
                a(button("View Stats API", className="btn btn-secondary"), href="/api/stats", target="_blank"),
                style="display: flex; gap: 1rem; justify-content: center; margin-top: 1.5rem;"
            ),
            className="hero"
        ),

        # Features grid
        div(
            div(
                h3("📁 File-Based Routing", className="card-title"),
                p("Zero configuration. Adding files to pages/ automatically registers web pages or API endpoints.", className="card-text"),
                span("Routing", className="badge"),
                className="card"
            ),
            div(
                h3("🚀 SSR & SSG Support", className="card-title"),
                p("Perform dynamic Server-Side Rendering or compile to high-performance static HTML for CDN hosting.", className="card-text"),
                span("Rendering", className="badge"),
                className="card"
            ),
            div(
                h3("🔌 Backend API Routes", className="card-title"),
                p("Define API routes in python. Support request query/JSON parsing, custom methods, and status codes.", className="card-text"),
                span("API", className="badge"),
                className="card"
            ),
            div(
                h3("🔥 Hot Reload (HMR)", className="card-title"),
                p("File watcher registers modifications instantly and sends reloads to browsers using native Server-Sent Events.", className="card-text"),
                span("Developer Experience", className="badge"),
                className="card"
            ),
            className="grid"
        ),

        # Server-Side Rendered dashboard
        div(
            div(
                h3("🖥️ System Monitor (Server-Side Rendered)", className="card-title"),
                p("This system telemetry table is rendered on the server dynamically during request execution using get_server_side_props().", className="card-text"),
                table(
                    tr(td("Python Executable"), td(python_version)),
                    tr(td("Host Operating System"), td(os_name)),
                    tr(td("Logical Processor Cores"), td(str(cpu_count))),
                    tr(td("Server Render Time"), td(server_time)),
                    tr(td("Process Active Uptime"), td(uptime)),
                    tr(td("HTTP Method Evaluated"), td(request_method)),
                    className="stats-table"
                ),
                className="card"
            ),
            className="grid"
        ),
        className="container"
    )
