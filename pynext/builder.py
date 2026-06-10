import os
import shutil
from typing import Dict, Any, List

from pynext.routing import resolve_routes, load_route_module, Route
from pynext.html import Element, html, head, body, meta, link, title, div
from pynext.server import load_env_files

def build_project(workspace_dir: str):
    """
    Builds the PyNext project into a set of static HTML files in the 'dist' directory.
    Processes SSG hooks (get_static_props and get_static_paths) and localization.
    """
    load_env_files(workspace_dir)
    pages_dir = os.path.join(workspace_dir, "pages")
    public_dir = os.path.join(workspace_dir, "public")
    dist_dir = os.path.join(workspace_dir, "dist")

    print("=" * 60)
    print("Starting Static Build (SSG) with PyNext...")
    print(f"Pages directory: {pages_dir}")
    print(f"Static assets:   {public_dir}")
    print(f"Output folder:   {dist_dir}")
    print("=" * 60)

    # 1. Clean build directory
    if os.path.exists(dist_dir):
        print(f"[Build] Cleaning existing output folder: {dist_dir}")
        shutil.rmtree(dist_dir)
    os.makedirs(dist_dir, exist_ok=True)

    # 2. Copy static files from public folder
    if os.path.exists(public_dir) and os.listdir(public_dir):
        print("[Build] Copying public folder assets...")
        for item in os.listdir(public_dir):
            src = os.path.join(public_dir, item)
            dst = os.path.join(dist_dir, item)
            if os.path.isdir(src):
                shutil.copytree(src, dst)
            else:
                shutil.copy2(src, dst)
        print("[Build] Assets copied successfully.")

    # 2b. Compile and copy all CSS module files into a single bundle
    css_content = []
    from pynext.server import compile_css_module, load_pynext_config
    
    search_dirs = []
    if os.path.exists(pages_dir):
        search_dirs.append(pages_dir)
    app_dir = os.path.join(workspace_dir, "app")
    if os.path.exists(app_dir):
        search_dirs.append(app_dir)
        
    for s_dir in search_dirs:
        for root, _, files in os.walk(s_dir):
            for file in files:
                if file.endswith(".module.css"):
                    full_path = os.path.join(root, file)
                    try:
                        compiled_css = compile_css_module(full_path)
                        rel = os.path.relpath(full_path, workspace_dir).replace("\\", "/")
                        css_content.append(f"/* {rel} */\n{compiled_css}\n")
                    except Exception as e:
                        print(f"[Build] Error compiling CSS Module {full_path}: {e}")
                        
    css_file_path = os.path.join(dist_dir, "pynext-modules.css")
    with open(css_file_path, "w", encoding="utf-8") as f:
        f.write("\n".join(css_content) if css_content else "/* No CSS modules loaded */")
    print(f"[Build] Written static CSS Modules bundle: {css_file_path}")

    # 3. Resolve all routes
    routes = resolve_routes(pages_dir)

    # 4. Resolve i18n config
    config = load_pynext_config(workspace_dir)
    i18n_config = config.get("i18n", {})
    locales = i18n_config.get("locales", [])
    default_locale = i18n_config.get("default_locale", "en")
    
    build_locales = locales if locales else [None]

    def get_default_doc_fallback(page_html: str) -> str:
        fallback_doc = html(
            head(
                meta(charset="utf-8"),
                meta(name="viewport", content="width=device-width, initial-scale=1.0"),
                title("PyNext Application"),
                link(rel="stylesheet", href="/global.css"),
                link(rel="preconnect", href="https://fonts.googleapis.com"),
                link(rel="preconnect", href="https://fonts.gstatic.com", crossOrigin="true"),
                link(href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap", rel="stylesheet"),
            ),
            body(
                div(page_html, id="__pynext")
            )
        )
        return fallback_doc.render()

    def render_page_html(route: Route, page_func, props: dict) -> str:
        """Renders page function with layouts and returns final HTML string."""
        if route.is_app_router:
            # App Router layout rendering
            content = page_func(**props)
            # Wrap nested layouts from innermost to outermost
            for layout_file in route.layout_files:
                try:
                    layout_mod = load_route_module(layout_file)
                    layout_func = getattr(layout_mod, "Layout", getattr(layout_mod, "layout", getattr(layout_mod, "default", None)))
                    if layout_func:
                        content = layout_func(content)
                except Exception as e:
                    print(f"[Build] Error rendering layout {layout_file}: {e}")

            page_html = content.render() if isinstance(content, Element) else str(content)
            
            if "<html" not in page_html.lower():
                final_html = get_default_doc_fallback(page_html)
            else:
                final_html = page_html
        else:
            # Pages Router rendering
            page_element = page_func(**props)
            page_html = page_element.render() if isinstance(page_element, Element) else str(page_element)

            # Apply global _app layout if defined
            app_file = os.path.join(pages_dir, "_app.py")
            if os.path.exists(app_file):
                try:
                    app_mod = load_route_module(app_file)
                    app_func = getattr(app_mod, "App", getattr(app_mod, "default", None))
                    if app_func:
                        app_element = app_func(page_func, props)
                        page_html = app_element.render() if isinstance(app_element, Element) else str(app_element)
                except Exception as e:
                    print(f"[Build] Warning: Failed to render custom App layout: {e}")

            # Apply global HTML shell _document if defined, otherwise fallback
            doc_file = os.path.join(pages_dir, "_document.py")
            if os.path.exists(doc_file):
                try:
                    doc_mod = load_route_module(doc_file)
                    doc_func = getattr(doc_mod, "Document", getattr(doc_mod, "default", None))
                    if doc_func:
                        doc_element = doc_func(page_html, "")
                        final_html = doc_element.render() if isinstance(doc_element, Element) else str(doc_element)
                    else:
                        final_html = get_default_doc_fallback(page_html)
                except Exception as e:
                    print(f"[Build] Warning: Failed to render custom Document wrapper: {e}")
                    final_html = get_default_doc_fallback(page_html)
            else:
                final_html = get_default_doc_fallback(page_html)

        # Automatically inject CSS modules bundle link if not already referenced
        if "/pynext-modules.css" not in final_html:
            final_html = final_html.replace("</head>", '<link rel="stylesheet" href="/pynext-modules.css" /></head>', 1)
            
        return final_html

    for r in routes:
        if r.is_api:
            # Exclude backend APIs from static compile
            print(f"[Build] Skipping backend endpoint API: {r.url_pattern}")
            continue

        try:
            mod = load_route_module(r.file_path)
            page_func = getattr(mod, "Page", getattr(mod, "page", getattr(mod, "default", None)))
            if not page_func:
                print(f"[Build] Warning: Skipping {r.url_pattern} - No page entry point (Page, page, or default).")
                continue

            get_static_paths = getattr(mod, "get_static_paths", getattr(mod, "getStaticPaths", None))
            get_static_props = getattr(mod, "get_static_props", getattr(mod, "getStaticProps", None))
            get_server_side_props = getattr(mod, "get_server_side_props", getattr(mod, "getServerSideProps", None))

            if get_server_side_props:
                print(f"[Build] Skipping SSR-only page (rendered at runtime): {r.url_pattern}")
                continue

            for loc in build_locales:
                is_default = (loc is None or loc == default_locale)
                locale_prefix = "" if is_default else loc

                # Case A: Dynamic Route (e.g. pages/posts/[id].py)
                if r.param_names:
                    if not get_static_paths:
                        print(f"[Build] Error: Dynamic route {r.url_pattern} missing 'get_static_paths'. Skipping.")
                        continue
                    if not get_static_props:
                        print(f"[Build] Error: Dynamic route {r.url_pattern} missing 'get_static_props'. Skipping.")
                        continue

                    paths_response = get_static_paths()
                    path_entries = paths_response.get("paths", [])
                    
                    for entry in path_entries:
                        params = entry.get("params", {})
                        # Ensure all path params are satisfied
                        unsatisfied = [p for p in r.param_names if p not in params]
                        if unsatisfied:
                            print(f"[Build] Error: Params {unsatisfied} missing in definition {params}. Skipping path.")
                            continue

                        # Execute get_static_props with current params context
                        context = {
                            "params": params,
                            "locale": loc or default_locale,
                            "locales": locales,
                            "defaultLocale": default_locale
                        }
                        props_res = get_static_props(context)
                        props = props_res.get("props", props_res) if isinstance(props_res, dict) else {}

                        # Construct actual URL path by replacing param placeholders
                        actual_url = r.url_pattern
                        for pk, pv in params.items():
                            actual_url = actual_url.replace(f"[{pk}]", str(pv))

                        # Prepend locale prefix if any
                        out_rel_path = actual_url.lstrip("/")
                        if locale_prefix:
                            out_rel_path = f"{locale_prefix}/{out_rel_path}"

                        if not out_rel_path or out_rel_path == "/":
                            out_rel_path = "index"

                        # Output as .html file
                        out_html_file = os.path.join(dist_dir, f"{out_rel_path}.html")
                        os.makedirs(os.path.dirname(out_html_file), exist_ok=True)

                        html_content = render_page_html(r, page_func, props)
                        with open(out_html_file, "w", encoding="utf-8") as f:
                            f.write(html_content)
                        print(f"[Build] Static SSG output: {actual_url} (locale={loc}) -> {out_html_file}")

                # Case B: Static Route (e.g. pages/about.py)
                else:
                    props = {}
                    if get_static_props:
                        context = {
                            "params": {},
                            "locale": loc or default_locale,
                            "locales": locales,
                            "defaultLocale": default_locale
                        }
                        props_res = get_static_props(context)
                        props = props_res.get("props", props_res) if isinstance(props_res, dict) else {}

                    out_rel_path = r.url_pattern.lstrip("/")
                    if locale_prefix:
                        out_rel_path = f"{locale_prefix}/{out_rel_path}" if out_rel_path else locale_prefix

                    if not out_rel_path or out_rel_path == "/":
                        out_rel_path = "index"

                    out_html_file = os.path.join(dist_dir, f"{out_rel_path}.html")
                    if out_html_file.endswith("/"):
                        out_html_file = os.path.join(out_html_file, "index.html")
                    elif not out_html_file.endswith(".html"):
                        out_html_file += ".html"

                    os.makedirs(os.path.dirname(out_html_file), exist_ok=True)

                    html_content = render_page_html(r, page_func, props)
                    with open(out_html_file, "w", encoding="utf-8") as f:
                        f.write(html_content)
                    print(f"[Build] Static SSG output: {r.url_pattern} (locale={loc}) -> {out_html_file}")

        except Exception as e:
            import traceback
            print(f"[Build] Failed to pre-render route {r.url_pattern}: {e}")
            traceback.print_exc()

    print("=" * 60)
    print("Static Site Generation (SSG) build completed!")
    print(f"Find your static files in: {dist_dir}")
    print("=" * 60)

