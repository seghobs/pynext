import os
import re
import sys
import json
import time
import queue
import urllib.parse
import threading
import hashlib
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from typing import Dict, Any, List, Optional

from pynext.routing import resolve_routes, load_route_module, Route
from pynext.html import Element, html, head, body, meta, link, script, div, title, style, h1, p, a, pre, start_render, collect_head_elements

def compile_css_module(filepath: str) -> str:
    """Reads a CSS Module file, hashes all selector classes, and returns the compiled CSS."""
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()
    # Remove CSS comments
    clean_content = re.sub(r'/\*.*?\*/', '', content, flags=re.DOTALL)
    # Find all class names (e.g. .button)
    class_names = re.findall(r'\.([a-zA-Z_][a-zA-Z0-9_-]*)', clean_content)
    file_hash = hashlib.md5(os.path.abspath(filepath).encode('utf-8')).hexdigest()[:8]
    compiled = content
    # Sort class names by length in descending order to avoid prefix conflicts during replace
    for cn in sorted(list(set(class_names)), key=len, reverse=True):
        compiled = re.sub(r'\.' + re.escape(cn) + r'\b', f".{cn}_{file_hash}", compiled)
    return compiled


# Native browser HMR client script
HMR_SCRIPT = """
(function() {
    console.log("[PyNext HMR] Connecting to reload server...");
    let eventSource = new EventSource("/_pynext/hmr");
    let badge = null;
    let overlay = null;
    let pulseStyle = null;
    
    function removeUI() {
        if (badge) badge.remove();
        if (overlay) overlay.remove();
        if (pulseStyle) pulseStyle.remove();
        badge = null;
        overlay = null;
        pulseStyle = null;
    }
    
    function showErrorUI(err) {
        removeUI();
        
        // Add style for animations
        pulseStyle = document.createElement("style");
        pulseStyle.id = "__pynext_error_styles";
        pulseStyle.innerText = `
            @keyframes __pynext_pulse {
                0% { transform: scale(1); box-shadow: 0 4px 15px rgba(239, 68, 68, 0.4); }
                50% { transform: scale(1.08); box-shadow: 0 6px 22px rgba(239, 68, 68, 0.7); }
                100% { transform: scale(1); box-shadow: 0 4px 15px rgba(239, 68, 68, 0.4); }
            }
        `;
        document.head.appendChild(pulseStyle);
        
        // Create Badge
        badge = document.createElement("div");
        badge.id = "__pynext_error_badge";
        badge.style.cssText = `
            position: fixed; bottom: 24px; left: 24px; width: 52px; height: 52px;
            border-radius: 50%; background: #ef4444; color: white; display: flex;
            align-items: center; justify-content: center; font-size: 22px; cursor: pointer;
            z-index: 999998; border: 2px solid white; animation: __pynext_pulse 2s infinite;
        `;
        badge.innerHTML = "⚠️";
        
        // Create Overlay
        overlay = document.createElement("div");
        overlay.id = "__pynext_error_overlay";
        overlay.style.cssText = `
            position: fixed; top: 0; left: 0; right: 0; bottom: 0;
            background: rgba(8, 11, 17, 0.94); backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px); z-index: 999999; display: flex;
            align-items: center; justify-content: center; padding: 20px;
            font-family: system-ui, -apple-system, sans-serif; color: #f8fafc;
        `;
        
        const card = document.createElement("div");
        card.style.cssText = `
            background: #0f131a; border: 1px solid rgba(239, 68, 68, 0.3);
            border-radius: 16px; max-width: 800px; width: 100%; max-height: 85vh;
            display: flex; flex-direction: column; box-shadow: 0 20px 45px rgba(0,0,0,0.6);
            overflow: hidden;
        `;
        
        card.innerHTML = `
            <div style="background: rgba(239, 68, 68, 0.08); border-bottom: 1px solid rgba(239, 68, 68, 0.15); padding: 18px 24px; display: flex; justify-content: space-between; align-items: center;">
                <div style="display: flex; align-items: center; gap: 10px;">
                    <span style="font-size: 1.4rem;">🚨</span>
                    <div>
                        <h2 style="margin: 0; font-size: 1.15rem; font-weight: 700; color: #f87171;">${err.title || "PyNext Development Compilation Error"}</h2>
                        <p style="margin: 3px 0 0 0; font-size: 0.8rem; color: #94a3b8;">${err.subtitle || "Syntax or import error detected inside pages/"}</p>
                    </div>
                </div>
                <button id="__pynext_error_close" style="background: transparent; border: none; color: #94a3b8; font-size: 28px; cursor: pointer; transition: color 0.2s; padding: 0 5px; line-height: 1;">&times;</button>
            </div>
            <div style="padding: 24px; overflow-y: auto; display: flex; flex-direction: column; gap: 20px;">
                <div>
                    <span style="font-size: 0.72rem; font-weight: 700; color: #ef4444; text-transform: uppercase; letter-spacing: 0.08em; display: block; margin-bottom: 4px;">Offending File</span>
                    <span style="font-family: monospace; color: #cbd5e1; font-size: 0.95rem; background: rgba(255,255,255,0.04); padding: 4px 8px; border-radius: 4px; border: 1px solid rgba(255,255,255,0.06); word-break: break-all;">${err.file}</span>
                </div>
                <div>
                    <span style="font-size: 0.72rem; font-weight: 700; color: #ef4444; text-transform: uppercase; letter-spacing: 0.08em; display: block; margin-bottom: 6px;">Error Details</span>
                    <div style="background: #080b11; border: 1px solid rgba(255,255,255,0.04); border-radius: 8px; padding: 16px; color: #fca5a5; font-family: monospace; font-size: 0.9rem; line-height: 1.5; white-space: pre-wrap; word-break: break-word;">${err.message}</div>
                </div>
                <div>
                    <span style="font-size: 0.72rem; font-weight: 700; color: #94a3b8; text-transform: uppercase; letter-spacing: 0.08em; display: block; margin-bottom: 6px;">Stack Trace</span>
                    <pre style="margin: 0; background: #080b11; border: 1px solid rgba(255,255,255,0.04); border-radius: 8px; padding: 16px; color: #94a3b8; font-family: monospace; font-size: 0.8rem; overflow-x: auto; line-height: 1.45; max-height: 220px;">${err.traceback}</pre>
                </div>
            </div>
        `;
        
        overlay.appendChild(card);
        document.body.appendChild(overlay);
        document.body.appendChild(badge);
        
        badge.addEventListener("click", () => {
            overlay.style.display = (overlay.style.display === "none") ? "flex" : "none";
        });
        
        const closeBtn = card.querySelector("#__pynext_error_close");
        closeBtn.addEventListener("click", () => {
            overlay.style.display = "none";
        });
        
        closeBtn.addEventListener("mouseenter", () => closeBtn.style.color = "#ffffff");
        closeBtn.addEventListener("mouseleave", () => closeBtn.style.color = "#94a3b8");
    }

    async function performFastRefresh() {
        console.log("[PyNext Fast Refresh] Hot-updating page content...");
        try {
            const state = [];
            document.querySelectorAll("input, textarea, select").forEach((el, index) => {
                const identifier = el.id || el.name || `__pynext_index_${index}`;
                state.push({
                    identifier,
                    value: el.value,
                    checked: el.checked,
                    type: el.type
                });
            });

            const href = window.location.pathname + window.location.search;
            const res = await fetch(href + (href.includes("?") ? "&" : "?") + "_pynext_data=1", {
                headers: { 'x-pynext-data': '1' }
            });
            if (!res.ok) {
                window.location.reload();
                return;
            }
            const data = await res.json();
            removeUI();

            const container = document.getElementById("__pynext");
            if (container) {
                container.innerHTML = data.html;
                const scripts = container.getElementsByTagName("script");
                for (let s of Array.from(scripts)) {
                    const newScript = document.createElement("script");
                    if (s.src) {
                        newScript.src = s.src;
                    } else {
                        newScript.textContent = s.textContent;
                    }
                    s.parentNode.replaceChild(newScript, s);
                }
            }

            document.querySelectorAll('[data-pynext-head="true"]').forEach(el => el.remove());
            if (data.title) {
                document.title = data.title;
            }
            if (data.head) {
                const tempDiv = document.createElement("div");
                tempDiv.innerHTML = data.head;
                Array.from(tempDiv.childNodes).forEach(node => {
                    if (node.nodeType === Node.ELEMENT_NODE) {
                        if (node.tagName === "TITLE") return;
                        document.head.appendChild(node);
                    }
                });
            }

            document.querySelectorAll("input, textarea, select").forEach((el, index) => {
                const identifier = el.id || el.name || `__pynext_index_${index}`;
                const saved = state.find(s => s.identifier === identifier);
                if (saved) {
                    if (el.type === "checkbox" || el.type === "radio") {
                        el.checked = saved.checked;
                    } else {
                        el.value = saved.value;
                    }
                    el.dispatchEvent(new Event('input', { bubbles: true }));
                    el.dispatchEvent(new Event('change', { bubbles: true }));
                }
            });
            console.log("[PyNext Fast Refresh] Page hot-updated cleanly.");
        } catch (e) {
            console.warn("[PyNext Fast Refresh] Failed, reloading...", e);
            window.location.reload();
        }
    }

    function setupEventListeners(source) {
        source.onmessage = function(event) {
            if (event.data === "reload") {
                performFastRefresh();
            }
        };
        
        source.addEventListener("pynext_error", function(event) {
            try {
                const err = JSON.parse(event.data);
                console.error("[PyNext HMR] Build Error: " + err.message);
                showErrorUI(err);
            } catch(e) {
                console.error("[PyNext HMR] Failed to parse build error metadata: ", e);
            }
        });
    }

    // Listen for client-side JavaScript runtime errors
    window.addEventListener('error', function(event) {
        const error = event.error;
        const msg = event.message || (error ? error.message : "Unknown Error");
        const file = event.filename || "Inline Script / HTML Attribute";
        const lineno = event.lineno;
        const colno = event.colno;
        const stack = error ? error.stack : "No stack trace available.";
        
        showErrorUI({
            title: "PyNext Client Runtime Error",
            subtitle: "Unhandled JavaScript exception caught in the browser context",
            file: `${file}:${lineno}:${colno}`,
            message: msg,
            traceback: stack
        });
    });

    window.addEventListener('unhandledrejection', function(event) {
        const reason = event.reason;
        const msg = reason ? (reason.message || String(reason)) : "Unhandled Promise Rejection";
        const stack = reason && reason.stack ? reason.stack : "No stack trace available.";
        
        showErrorUI({
            title: "PyNext Client Runtime Error",
            subtitle: "Unhandled promise rejection detected in browser",
            file: "Promise Rejection / Async Task",
            message: msg,
            traceback: stack
        });
    });

    setupEventListeners(eventSource);
    
    eventSource.onerror = function() {
        console.warn("[PyNext HMR] Connection lost. Reconnecting...");
        eventSource.close();
        setTimeout(connect, 1500);
    };

    function connect() {
        eventSource = new EventSource("/_pynext/hmr");
        setupEventListeners(eventSource);
        eventSource.onerror = function() {
            eventSource.close();
            setTimeout(connect, 1500);
        };
    }
})();
"""

CLIENT_ROUTER_SCRIPT = """
(function() {
    console.log("[PyNext Router] Initializing client-side router with Intersection Link Prefetching...");
    
    const prefetchCache = new Map();
    
    async function prefetch(href) {
        if (prefetchCache.has(href)) return;
        try {
            console.log("[PyNext Router] Prefetching: " + href);
            const res = await fetch(href + (href.includes("?") ? "&" : "?") + "_pynext_data=1", {
                headers: { 'x-pynext-data': '1' }
            });
            if (res.ok) {
                const data = await res.json();
                prefetchCache.set(href, data);
                console.log("[PyNext Router] Prefetched and cached data for: " + href);
            }
        } catch (e) {
            console.warn("[PyNext Router] Prefetch failed: " + href, e);
        }
    }
    
    async function navigateTo(href, pushState = true) {
        try {
            console.log("[PyNext Router] Navigating to: " + href);
            let data;
            if (prefetchCache.has(href)) {
                console.log("[PyNext Router] Cache hit for: " + href);
                data = prefetchCache.get(href);
            } else {
                console.log("[PyNext Router] Cache miss, fetching: " + href);
                const res = await fetch(href + (href.includes("?") ? "&" : "?") + "_pynext_data=1", {
                    headers: { 'x-pynext-data': '1' }
                });
                if (!res.ok) {
                    window.location.href = href;
                    return;
                }
                data = await res.json();
            }
            
            // Update page content
            const container = document.getElementById("__pynext");
            if (container) {
                container.innerHTML = data.html;
                // Execute any inline or external script tags inside the content
                const scripts = container.getElementsByTagName("script");
                for (let s of Array.from(scripts)) {
                    const newScript = document.createElement("script");
                    if (s.src) {
                        newScript.src = s.src;
                    } else {
                        newScript.textContent = s.textContent;
                    }
                    s.parentNode.replaceChild(newScript, s);
                }
            }
            
            // Clean up previous dynamic head tags
            document.querySelectorAll('[data-pynext-head="true"]').forEach(el => el.remove());

            // Update title if exists
            if (data.title) {
                document.title = data.title;
            }

            // Add new dynamic head elements
            if (data.head) {
                const tempDiv = document.createElement("div");
                tempDiv.innerHTML = data.head;
                Array.from(tempDiv.childNodes).forEach(node => {
                    if (node.nodeType === Node.ELEMENT_NODE) {
                        if (node.tagName === "TITLE") return;
                        document.head.appendChild(node);
                    }
                });
            }
            
            if (pushState) {
                history.pushState({ href }, '', href);
            }
            window.scrollTo(0, 0);
        } catch (e) {
            console.error("[PyNext Router] Navigation failed: ", e);
            window.location.href = href;
        }
    }
    
    document.addEventListener("click", function(e) {
        let target = e.target;
        while (target && target.tagName !== "A") {
            target = target.parentNode;
        }
        if (target && target.getAttribute("data-pynext-link") === "true") {
            const href = target.getAttribute("href");
            if (href && href.startsWith("/") && !href.startsWith("//")) {
                e.preventDefault();
                navigateTo(href);
            }
        }
    });
    
    window.addEventListener("popstate", function(e) {
        navigateTo(window.location.pathname, false);
    });

    // IntersectionObserver to prefetch links entering viewport
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const link = entry.target;
                const href = link.getAttribute("href");
                if (href && href.startsWith("/") && !href.startsWith("//")) {
                    prefetch(href);
                }
                observer.unobserve(link); // Prefetch only once
            }
        });
    }, { rootMargin: "200px" });

    function observeLinks() {
        document.querySelectorAll('a[data-pynext-link="true"]').forEach(link => {
            observer.observe(link);
        });
    }

    // Run initially and observe dynamic link updates via MutationObserver
    observeLinks();
    const mutationObserver = new MutationObserver(() => {
        observeLinks();
    });
    mutationObserver.observe(document.body, { childList: true, subtree: true });
})();
"""

class PyNextRequest:
    """
    Unified request wrapper for PyNext routes (both SSR and API).
    """
    def __init__(self, method: str, path: str, headers: Dict[str, str], query: Dict[str, List[str]], body: bytes, params: Dict[str, str], locale: str = "en"):
        self.method = method.upper()
        self.path = path
        self.headers = headers
        self.query = {k: v[0] if len(v) == 1 else v for k, v in query.items()}
        self.body = body
        self.params = params
        self.locale = locale
        self._json = None


    @property
    def json(self) -> Dict[str, Any]:
        """Lazy-loaded JSON parser for request body."""
        if self._json is None and self.body:
            try:
                self._json = json.loads(self.body.decode('utf-8'))
            except Exception:
                self._json = {}
        return self._json or {}

    @property
    def cookies(self) -> Dict[str, str]:
        """Lazy-loaded cookies parser."""
        if not hasattr(self, "_cookies"):
            cookies_dict = {}
            cookie_header = self.headers.get("Cookie", "")
            if cookie_header:
                for item in cookie_header.split(";"):
                    if "=" in item:
                        k, v = item.split("=", 1)
                        cookies_dict[k.strip()] = v.strip()
            self._cookies = cookies_dict
        return self._cookies


class PyNextResponse:
    """
    Next.js-like response helper for API routes, supporting method chaining (e.g. res.status().json()).
    """
    def __init__(self):
        self.status_code = 200
        self.headers = {}
        self.body = None

    def status(self, code: int):
        self.status_code = code
        return self

    def json(self, data: Any):
        self.body = data
        self.headers["Content-Type"] = "application/json; charset=utf-8"
        return self

    def send(self, data: Any):
        self.body = data
        return self


class HMRManager:
    """
    Handles live reload notifications by managing active Server-Sent Events (SSE) streams.
    Supports broadcasting browser reloads and build errors.
    """
    def __init__(self):
        self.clients = set()
        self.lock = threading.Lock()
        self.last_error = None

    def register(self, q: queue.Queue):
        with self.lock:
            self.clients.add(q)
            # If server has an active compile error, send it to the client immediately on connection
            if self.last_error:
                try:
                    q.put_nowait(self.last_error)
                except queue.Full:
                    pass

    def unregister(self, q: queue.Queue):
        with self.lock:
            self.clients.discard(q)

    def trigger_reload(self):
        with self.lock:
            self.last_error = None
            for q in list(self.clients):
                try:
                    q.put_nowait("reload")
                except queue.Full:
                    pass

    def trigger_error(self, message: str, file: str, traceback: str):
        error_data = {
            "type": "error",
            "message": message,
            "file": file,
            "traceback": traceback
        }
        with self.lock:
            self.last_error = error_data
            for q in list(self.clients):
                try:
                    q.put_nowait(error_data)
                except queue.Full:
                    pass


class FileWatcher(threading.Thread):
    """
    Monitors folders for modifications, additions, or deletions without external dependencies.
    """
    def __init__(self, watch_dirs: List[str], callback, interval: float = 0.5):
        super().__init__(daemon=True)
        self.watch_dirs = [os.path.abspath(d) for d in watch_dirs]
        self.callback = callback
        self.interval = interval
        self.last_mtimes = self._get_mtimes()

    def _get_mtimes(self) -> Dict[str, float]:
        mtimes = {}
        for d in self.watch_dirs:
            if not os.path.exists(d):
                continue
            for root, _, files in os.walk(d):
                for file in files:
                    # Skip temporary/backup files or python cache
                    if file.endswith((".pyc", ".pyo", "~", ".tmp")) or "__pycache__" in root:
                        continue
                    full_path = os.path.join(root, file)
                    try:
                        mtimes[full_path] = os.path.getmtime(full_path)
                    except OSError:
                        pass
        return mtimes

    def run(self):
        while True:
            time.sleep(self.interval)
            current_mtimes = self._get_mtimes()
            changed = False
            
            # Check for file changes/additions
            for path, mtime in current_mtimes.items():
                if path not in self.last_mtimes or self.last_mtimes[path] != mtime:
                    changed = True
                    break
            
            # Check for file deletions
            if not changed:
                for path in self.last_mtimes:
                    if path not in current_mtimes:
                        changed = True
                        break
            
            if changed:
                self.last_mtimes = current_mtimes
                self.callback()


class PyNextRequestHandler(BaseHTTPRequestHandler):
    """
    Base HTTP Request Handler routing endpoints to SSR Pages or API handlers.
    """
    # Disable default logging to keep terminal output clean and customized
    def log_message(self, format, *args):
        pass

    def do_GET(self):
        self.handle_request()

    def do_POST(self):
        self.handle_request()

    def do_PUT(self):
        self.handle_request()

    def do_DELETE(self):
        self.handle_request()

    def handle_request(self):
        parsed_url = urllib.parse.urlparse(self.path)
        path = parsed_url.path
        query = urllib.parse.parse_qs(parsed_url.query)

        # i18n Localization handling
        i18n_config = getattr(self.server, "pynext_config", {}).get("i18n", {})
        locales = i18n_config.get("locales", [])
        default_locale = i18n_config.get("default_locale", "en")
        
        locale = default_locale
        original_path = path
        
        if locales:
            parts = [p for p in path.split("/") if p]
            if parts and parts[0] in locales:
                locale = parts[0]
                path = "/" + "/".join(parts[1:])
            else:
                # If no locale prefix is present, check Accept-Language and redirect if needed
                is_system = any(original_path.startswith(prefix) for prefix in ["/api", "/_pynext", "/static", "/pynext-modules.css"])
                if not is_system and (original_path == "/" or original_path == ""):
                    accept_lang = self.headers.get("Accept-Language", "")
                    preferred = None
                    if accept_lang:
                        match = re.match(r'^([a-zA-Z]{2})', accept_lang.strip())
                        if match:
                            preferred = match.group(1).lower()
                    if preferred and preferred in locales and preferred != default_locale:
                        redirect_path = f"/{preferred}{original_path}"
                        if parsed_url.query:
                            redirect_path += f"?{parsed_url.query}"
                        print(f"[PyNext i18n] Redirecting to preferred locale: {original_path} -> {redirect_path}")
                        self.send_response(307)
                        self.send_header("Location", redirect_path)
                        self.end_headers()
                        self.wfile.write(b"")
                        return

        # 1a. Handle Config-based Redirects
        redirects = getattr(self.server, "pynext_config", {}).get("redirects", [])
        for rule in redirects:
            source = rule.get("source", "")
            destination = rule.get("destination", "")
            permanent = rule.get("permanent", False)
            
            pattern = source
            if ":" in source:
                pattern = re.sub(r':([a-zA-Z0-9_]+)', r'(?P<\1>[^/]+)', source)
            if not pattern.startswith("^"):
                pattern = "^" + pattern
            if not pattern.endswith("$"):
                pattern = pattern + "$"
                
            match = re.match(pattern, path)
            if match:
                dest = destination
                for k, v in match.groupdict().items():
                    dest = dest.replace(f":{k}", v)
                status = 308 if permanent else 307
                print(f"[PyNext] Config Redirect: {path} -> {dest} ({status})")
                self.send_response(status)
                self.send_header("Location", dest)
                self.end_headers()
                self.wfile.write(b"")
                return

        # 1b. Handle Config-based Rewrites
        rewrites = getattr(self.server, "pynext_config", {}).get("rewrites", [])
        for rule in rewrites:
            source = rule.get("source", "")
            destination = rule.get("destination", "")
            
            pattern = source
            if ":" in source:
                pattern = re.sub(r':([a-zA-Z0-9_]+)', r'(?P<\1>[^/]+)', source)
            if not pattern.startswith("^"):
                pattern = "^" + pattern
            if not pattern.endswith("$"):
                pattern = pattern + "$"
                
            match = re.match(pattern, path)
            if match:
                dest = destination
                for k, v in match.groupdict().items():
                    dest = dest.replace(f":{k}", v)
                print(f"[PyNext] Config Rewrite: {path} -> {dest}")
                path = dest
                if "?" in dest:
                    dest_path, dest_query = dest.split("?", 1)
                    path = dest_path
                    query.update(urllib.parse.parse_qs(dest_query))
                break

        # 1c. Handle HMR SSE connection (development mode only)
        if path == "/_pynext/hmr" and self.server.dev_mode:
            self.handle_hmr_sse()
            return

        # 1d. Serve CSS modules dynamic bundle
        if path == "/pynext-modules.css":
            self.serve_pynext_modules_css()
            return

        # 2. Check and serve static files from the 'public/' directory
        if self.serve_public_file(path):
            return

        # 2b. In production mode, serve pre-rendered SSG pages from 'dist/' if available
        if not self.server.dev_mode:
            if self.serve_dist_file(path):
                return

        # 3. Read body bytes (needed for APIs)
        content_length = int(self.headers.get('Content-Length', 0))
        body_bytes = self.rfile.read(content_length) if content_length > 0 else b""

        # Construct Unified Request Context
        req = PyNextRequest(
            method=self.command,
            path=self.path,
            headers={k: v for k, v in self.headers.items()},
            query=query,
            body=body_bytes,
            params={},
            locale=locale
        )

        # 3b. Execute Middleware if defined (pages/middleware.py)
        middleware_file = os.path.join(self.server.pages_dir, "middleware.py")
        if os.path.exists(middleware_file):
            try:
                mid_mod = load_route_module(middleware_file, force_reload=self.server.dev_mode)
                mid_func = getattr(mid_mod, "middleware", getattr(mid_mod, "default", None))
                if mid_func:
                    mid_res = mid_func(req)
                    if mid_res is not None:
                        self.send_api_result(mid_res)
                        return
            except Exception as e:
                print(f"[PyNext] Middleware execution error: {e}")
                import traceback
                traceback.print_exc()

        # 4. Resolve Route using Router
        matched_route = None
        route_params = {}
        for r in self.server.routes:
            params = r.match(path)
            if params is not None:
                matched_route = r
                route_params = params
                break

        if not matched_route:
            self.send_404()
            return

        # Populate route params in request context
        req.params = route_params

        if matched_route.is_api:
            self.execute_api(matched_route, req)
        else:
            self.execute_ssr(matched_route, req)


    def handle_hmr_sse(self):
        """Serves the keep-alive EventSource endpoint for HMR."""
        self.send_response(200)
        self.send_header('Content-Type', 'text/event-stream')
        self.send_header('Cache-Control', 'no-cache')
        self.send_header('Connection', 'keep-alive')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()

        # Send initial keepalive comment
        try:
            self.wfile.write(b": keepalive\n\n")
            self.wfile.flush()
        except OSError:
            return

        q = queue.Queue(maxsize=5)
        self.server.hmr_manager.register(q)

        try:
            while True:
                try:
                    event = q.get(timeout=8.0)
                    if event == "reload":
                        self.wfile.write(b"data: reload\n\n")
                        self.wfile.flush()
                        break  # Browser will reconnect automatically
                    elif isinstance(event, dict) and event.get("type") == "error":
                        # Write structured error payload
                        data_str = json.dumps(event)
                        self.wfile.write(f"event: pynext_error\ndata: {data_str}\n\n".encode("utf-8"))
                        self.wfile.flush()
                except queue.Empty:
                    # Regular keep-alive ping
                    self.wfile.write(b": keepalive\n\n")
                    self.wfile.flush()
        except OSError:
            pass
        finally:
            self.server.hmr_manager.unregister(q)

    def serve_pynext_modules_css(self):
        """Compiles and merges all .module.css files from pages/ and app/ and serves them."""
        css_content = []
        search_dirs = []
        if os.path.exists(self.server.pages_dir):
            search_dirs.append(self.server.pages_dir)
        
        app_dir = os.path.join(os.getcwd(), "app")
        if os.path.exists(app_dir):
            search_dirs.append(app_dir)
            
        for s_dir in search_dirs:
            for root, _, files in os.walk(s_dir):
                for file in files:
                    if file.endswith(".module.css"):
                        full_path = os.path.join(root, file)
                        try:
                            compiled_css = compile_css_module(full_path)
                            rel = os.path.relpath(full_path, os.getcwd()).replace("\\", "/")
                            css_content.append(f"/* {rel} */\n{compiled_css}\n")
                        except Exception as e:
                            print(f"[PyNext] Error compiling CSS Module {full_path}: {e}")
                            
        full_css = "\n".join(css_content).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/css; charset=utf-8")
        self.send_header("Content-Length", str(len(full_css)))
        self.end_headers()
        self.wfile.write(full_css)
        print(f"[PyNext] Served merged CSS Modules - 200 OK")

    def serve_public_file(self, path: str) -> bool:

        """Looks for a static file in the public directory and serves it if found."""
        # Prevent directory traversal attacks
        clean_path = path.lstrip("/").replace("..", "")
        public_file = os.path.join(self.server.public_dir, clean_path)

        if os.path.exists(public_file) and os.path.isfile(public_file):
            try:
                with open(public_file, 'rb') as f:
                    content = f.read()
                
                self.send_response(200)
                ext = os.path.splitext(public_file)[1].lower()
                content_types = {
                    ".html": "text/html; charset=utf-8",
                    ".css": "text/css; charset=utf-8",
                    ".js": "application/javascript; charset=utf-8",
                    ".json": "application/json; charset=utf-8",
                    ".png": "image/png",
                    ".jpg": "image/jpeg",
                    ".jpeg": "image/jpeg",
                    ".gif": "image/gif",
                    ".svg": "image/svg+xml",
                    ".ico": "image/x-icon",
                    ".txt": "text/plain; charset=utf-8",
                }
                content_type = content_types.get(ext, "application/octet-stream")
                self.send_header('Content-Type', content_type)
                self.send_header('Content-Length', str(len(content)))
                self.end_headers()
                self.wfile.write(content)
                print(f"[PyNext] Serve Static: {path} -> {content_type}")
                return True
            except Exception as e:
                print(f"[PyNext] Failed to serve static file: {e}")
                self.send_error(500, f"Static asset loading error: {e}")
                return True
        return False

    def serve_dist_file(self, path: str) -> bool:
        """In production mode, attempts to find and serve a pre-rendered SSG page from dist/."""
        clean_path = path.lstrip("/").replace("..", "")
        if not clean_path:
            clean_path = "index"
        
        # Check for HTML file
        dist_file = os.path.join(self.server.dist_dir, clean_path)
        if not dist_file.endswith(".html"):
            dist_file += ".html"

        if os.path.exists(dist_file) and os.path.isfile(dist_file):
            try:
                with open(dist_file, 'rb') as f:
                    content = f.read()
                
                self.send_response(200)
                self.send_header('Content-Type', 'text/html; charset=utf-8')
                self.send_header('Content-Length', str(len(content)))
                self.end_headers()
                self.wfile.write(content)
                print(f"[PyNext] Serve Pre-rendered Page: {path} -> {dist_file}")
                return True
            except Exception as e:
                print(f"[PyNext] Failed to serve prebuilt file: {e}")
        return False

    def execute_api(self, route: Route, req: PyNextRequest):
        """Loads and executes the API route handler, writing JSON responses."""
        try:
            mod = load_route_module(route.file_path, force_reload=self.server.dev_mode)
            
            # Find the appropriate handler function
            # Support method-specific handlers (get, post, etc.) or a general "handler"
            method_func_name = req.method.lower()
            handler_func = getattr(mod, method_func_name, getattr(mod, "handler", None))

            if not handler_func:
                self.send_response(405)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"error": f"Method {req.method} not supported"}).encode("utf-8"))
                return

            import inspect
            sig = inspect.signature(handler_func)
            res = PyNextResponse()

            if len(sig.parameters) >= 2:
                result = handler_func(req, res)
                if res.body is not None:
                    # Map to the format processed by send_api_result
                    result = (res.body, res.status_code, res.headers)
            else:
                result = handler_func(req)

            self.send_api_result(result)
            print(f"[PyNext] API {req.method} {req.path} - 200 OK")

        except Exception as e:
            import traceback
            traceback.print_exc()
            self.send_response(500)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({
                "error": "Internal Server Error",
                "details": str(e)
            }).encode("utf-8"))

    def send_api_result(self, result):
        """Helper to process API results supporting dicts, tuples (body, status, headers)."""
        data = result
        status = 200
        headers = {}

        if isinstance(result, tuple):
            if len(result) == 2:
                data, status = result
            elif len(result) == 3:
                data, status, headers = result

        content_type = headers.get("Content-Type", None)
        
        if isinstance(data, (dict, list)):
            body_bytes = json.dumps(data).encode('utf-8')
            if not content_type:
                headers["Content-Type"] = "application/json; charset=utf-8"
        else:
            body_bytes = str(data).encode('utf-8')
            if not content_type:
                headers["Content-Type"] = "text/plain; charset=utf-8"

        self.send_response(status)
        for k, v in headers.items():
            self.send_header(k, v)
        self.send_header('Content-Length', str(len(body_bytes)))
        self.end_headers()
        self.wfile.write(body_bytes)

    def resolve_and_render_slots(self, layout_file: str, route: Route, req: PyNextRequest) -> dict:
        """Finds and renders parallel slot folders starting with @ for the given layout and route."""
        layout_dir = os.path.dirname(layout_file)
        slots = {}
        if not os.path.exists(layout_dir):
            return slots
            
        for item in os.listdir(layout_dir):
            if item.startswith("@") and os.path.isdir(os.path.join(layout_dir, item)):
                slot_name = item[1:]
                slot_dir = os.path.join(layout_dir, item)
                
                # Find the path relative to layout_dir
                route_dir = os.path.dirname(route.file_path)
                rel_dir = os.path.relpath(route_dir, layout_dir)
                
                search_paths = []
                if rel_dir != ".":
                    search_paths.append(os.path.join(slot_dir, rel_dir, "page.py"))
                    search_paths.append(os.path.join(slot_dir, rel_dir, "default.py"))
                    
                    # Bubble up default.py
                    parts = rel_dir.replace("\\", "/").split("/")
                    for i in range(len(parts) - 1, 0, -1):
                        sub = os.path.sep.join(parts[:i])
                        search_paths.append(os.path.join(slot_dir, sub, "default.py"))
                
                search_paths.append(os.path.join(slot_dir, "default.py"))
                search_paths.append(os.path.join(slot_dir, "page.py"))
                
                found_file = None
                for p_path in search_paths:
                    if os.path.exists(p_path) and os.path.isfile(p_path):
                        found_file = p_path
                        break
                
                if found_file:
                    try:
                        slot_mod = load_route_module(found_file, force_reload=self.server.dev_mode)
                        slot_func = getattr(slot_mod, "Page", getattr(slot_mod, "page", getattr(slot_mod, "default", None)))
                        if slot_func:
                            slot_props = {}
                            slot_props_func = getattr(slot_mod, "get_server_side_props", getattr(slot_mod, "getServerSideProps", None))
                            if not slot_props_func:
                                slot_props_func = getattr(slot_mod, "get_static_props", getattr(slot_mod, "getStaticProps", None))
                            if slot_props_func:
                                i18n_config = getattr(self.server, "pynext_config", {}).get("i18n", {})
                                locales = i18n_config.get("locales", [])
                                default_locale = i18n_config.get("default_locale", "en")
                                context = {
                                    "params": req.params,
                                    "query": req.query,
                                    "req": req,
                                    "locale": req.locale,
                                    "locales": locales,
                                    "defaultLocale": default_locale
                                }
                                props_res = slot_props_func(context)
                                if isinstance(props_res, dict):
                                    slot_props = props_res.get("props", props_res)
                            
                            try:
                                slot_element = slot_func(**slot_props)
                            except TypeError:
                                slot_element = slot_func()
                            
                            slots[slot_name] = slot_element.render() if hasattr(slot_element, "render") else str(slot_element)
                    except Exception as e:
                        print(f"[PyNext Parallel Routes] Error rendering slot {slot_name} from {found_file}: {e}")
                        slots[slot_name] = f"<div style='color:red;'>Slot Error ({slot_name}): {e}</div>"
                else:
                    slots[slot_name] = ""
        return slots

    def run_ssr_compilation(self, route: Route, req: PyNextRequest) -> dict:
        """Performs the actual HTML rendering and layout bundling for a page route."""
        inner_html = ""
        # 1. Import or reload the page module
        mod = load_route_module(route.file_path, force_reload=self.server.dev_mode)
        
        # Check for "use client" directive
        is_client_component = False
        try:
            with open(route.file_path, "r", encoding="utf-8") as f:
                first_lines = [f.readline() for _ in range(5)]
            for line in first_lines:
                clean_line = line.strip().strip("'\"")
                if clean_line == "use client":
                    is_client_component = True
                    break
        except Exception:
            pass
        if is_client_component:
            print(f"[PyNext] Client Component active: {route.file_path}")

        # Locate target page function (Page, page, default)
        page_func = getattr(mod, "Page", getattr(mod, "page", getattr(mod, "default", None)))
        if not page_func:
            raise AttributeError(f"No entry point Page, page, or default function found in {route.file_path}")

        # 2. Fetch server-side props or static props if defined
        props = {}
        revalidate = None
        ssr_props_func = getattr(mod, "get_server_side_props", getattr(mod, "getServerSideProps", None))
        if not ssr_props_func:
            ssr_props_func = getattr(mod, "get_static_props", getattr(mod, "getStaticProps", None))
            
        if ssr_props_func:
            i18n_config = getattr(self.server, "pynext_config", {}).get("i18n", {})
            locales = i18n_config.get("locales", [])
            default_locale = i18n_config.get("default_locale", "en")
            context = {
                "params": req.params,
                "query": req.query,
                "req": req,
                "locale": req.locale,
                "locales": locales,
                "defaultLocale": default_locale
            }
            props_res = ssr_props_func(context)
            if isinstance(props_res, dict):
                props = props_res.get("props", props_res)
                revalidate = props_res.get("revalidate", None)

        # 3. Call Page component with Props (using Head element collection context)
        start_render()
        
        # 4. Handle rendering logic (App Router vs Pages Router)
        if route.is_app_router:
            # App Router rendering
            content = page_func(**props)
            inner_html = content.render() if isinstance(content, Element) else str(content)
            
            # Wrap content in a suspense placeholder div for Suspense/Streaming replacement matching
            content = div(content, id="pynext_suspense_placeholder")
            
            # Wrap nested layouts from innermost to outermost
            for layout_file in route.layout_files:
                layout_mod = load_route_module(layout_file, force_reload=self.server.dev_mode)
                layout_func = getattr(layout_mod, "Layout", getattr(layout_mod, "layout", getattr(layout_mod, "default", None)))
                if layout_func:
                    slots = self.resolve_and_render_slots(layout_file, route, req)
                    import inspect
                    sig = inspect.signature(layout_func)
                    has_kwargs = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in sig.parameters.values())
                    if has_kwargs:
                        content = layout_func(content, **slots)
                    else:
                        valid_slots = {k: v for k, v in slots.items() if k in sig.parameters}
                        content = layout_func(content, **valid_slots)
            
            page_html = content.render() if isinstance(content, Element) else str(content)
        else:
            # Pages Router rendering
            page_element = page_func(**props)
            page_html = page_element.render() if isinstance(page_element, Element) else str(page_element)

            # Apply Custom App layout wrapper (_app.py) if existing
            app_file = os.path.join(self.server.pages_dir, "_app.py")
            if os.path.exists(app_file):
                app_mod = load_route_module(app_file, force_reload=self.server.dev_mode)
                app_func = getattr(app_mod, "App", getattr(app_mod, "default", None))
                if app_func:
                    app_element = app_func(page_func, props)
                    page_html = app_element.render() if isinstance(app_element, Element) else str(app_element)

        # Collect dynamic head tags
        head_elements = collect_head_elements()
        head_content = "".join(head_elements)
        
        # Extract page title if defined
        page_title = None
        if head_content:
            import re
            title_match = re.search(r"<title>(.*?)</title>", head_content, re.IGNORECASE)
            if title_match:
                page_title = title_match.group(1)

        # 5. Inject Client scripts (Router is always injected, HMR only in dev_mode)
        script_injected = CLIENT_ROUTER_SCRIPT
        if self.server.dev_mode:
            script_injected += "\n" + HMR_SCRIPT

        # 6. Establish final HTML document structure
        if route.is_app_router:
            # App Router handles its own <html> tags in root layout.
            # If not present, wrap it in get_default_document
            if "<html" not in page_html.lower():
                final_html = self.get_default_document(page_html, script_injected)
            else:
                # Wrap body contents in <div id="__pynext">...</div> for SPA router compatibility
                body_start = page_html.find("<body")
                if body_start != -1:
                    body_tag_end = page_html.find(">", body_start)
                    body_close = page_html.find("</body>", body_tag_end)
                    if body_close != -1:
                        before_body = page_html[:body_tag_end + 1]
                        body_content = page_html[body_tag_end + 1:body_close]
                        after_body = page_html[body_close:]
                        page_html = f'{before_body}<div id="__pynext">{body_content}</div>{after_body}'
                
                final_html = page_html
                # Inject scripts right before </body> or append
                script_tag = f"<script>{script_injected}</script>"
                if "</body>" in final_html:
                    final_html = final_html.replace("</body>", f"{script_tag}</body>", 1)
                else:
                    final_html += script_tag
        else:
            # Pages Router applies Custom Document HTML shell (_document.py) if existing, otherwise fallback
            doc_file = os.path.join(self.server.pages_dir, "_document.py")
            if os.path.exists(doc_file):
                doc_mod = load_route_module(doc_file, force_reload=self.server.dev_mode)
                doc_func = getattr(doc_mod, "Document", getattr(doc_mod, "default", None))
                if doc_func:
                    doc_element = doc_func(page_html, script_injected)
                    final_html = doc_element.render() if isinstance(doc_element, Element) else str(doc_element)
                else:
                    final_html = self.get_default_document(page_html, script_injected)
            else:
                final_html = self.get_default_document(page_html, script_injected)

        # If dynamic head content was collected, inject it into the document's <head>
        if head_content:
            final_html = final_html.replace("</head>", f"{head_content}</head>", 1)

        # Automatically inject CSS modules bundle link if not already referenced
        if "/pynext-modules.css" not in final_html:
            final_html = final_html.replace("</head>", '<link rel="stylesheet" href="/pynext-modules.css" /></head>', 1)

        # Automatically inject Alpine.js CDN script if not already referenced
        if "cdn.jsdelivr.net/npm/alpinejs" not in final_html:
            final_html = final_html.replace("</head>", '<script src="https://cdn.jsdelivr.net/npm/alpinejs@3.x.x/dist/cdn.min.js" defer></script></head>', 1)

        if is_client_component:
            client_log_tag = f'<script>console.log("[PyNext] Hydrating Client Component: {route.url_pattern}");</script>'
            if "</body>" in final_html:
                final_html = final_html.replace("</body>", f"{client_log_tag}</body>", 1)
            else:
                final_html += client_log_tag

        html_payload = page_html
        if route.is_app_router:
            body_start = html_payload.find("<body")
            if body_start != -1:
                body_tag_end = html_payload.find(">", body_start)
                body_close = html_payload.find("</body>", body_tag_end)
                if body_close != -1:
                    html_payload = html_payload[body_tag_end + 1:body_close]

        return {
            "props": props,
            "html_payload": html_payload,
            "page_title": page_title,
            "head_content": head_content,
            "final_html": final_html,
            "revalidate": revalidate,
            "inner_html": inner_html if route.is_app_router else page_html
        }

    def execute_ssr(self, route: Route, req: PyNextRequest):
        """Executes SSR, checking and managing background ISR caches if configured."""
        try:
            cache_key = f"{req.locale}_{route.url_pattern}_{json.dumps(req.params)}"
            is_data_req = req.headers.get("x-pynext-data") or req.query.get("_pynext_data")

            # Initialize cache dictionary on server if missing
            if not hasattr(self.server, "isr_cache"):
                self.server.isr_cache = {}

            # 1. Stale-While-Revalidate cache check (ISR)
            cache_entry = self.server.isr_cache.get(cache_key)
            if cache_entry:
                age = time.time() - cache_entry["last_built"]
                revalidate = cache_entry["revalidate"]

                # Serve cached content instantly
                if is_data_req:
                    res_data = {
                        "props": cache_entry["props"],
                        "html": cache_entry["html_payload"],
                        "title": cache_entry["page_title"],
                        "head": cache_entry["head_content"]
                    }
                    body_bytes = json.dumps(res_data).encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json; charset=utf-8")
                    self.send_header("Content-Length", str(len(body_bytes)))
                    self.end_headers()
                    self.wfile.write(body_bytes)
                else:
                    html_bytes = cache_entry["final_html"].encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.send_header("Content-Length", str(len(html_bytes)))
                    self.end_headers()
                    self.wfile.write(html_bytes)

                # Revalidate in background if cache expired
                if revalidate and age >= revalidate:
                    print(f"[PyNext ISR] Stale cache hit for {req.path} (age: {int(age)}s, revalidate: {revalidate}s). Revalidating in background...")
                    def reval_task():
                        try:
                            comp = self.run_ssr_compilation(route, req)
                            if comp["revalidate"]:
                                self.server.isr_cache[cache_key] = {
                                    **comp,
                                    "last_built": time.time()
                                }
                                print(f"[PyNext ISR] Background revalidation completed for {req.path}.")
                        except Exception as ex:
                            print(f"[PyNext ISR] Background revalidation error: {ex}")
                    threading.Thread(target=reval_task, daemon=True).start()
                else:
                    print(f"[PyNext ISR] Fresh cache hit for {req.path} (age: {int(age)}s).")
                return

            # 1.5. HTML Streaming with Suspense check
            loading_file = None
            if route.is_app_router and not is_data_req:
                current_dir = os.path.dirname(route.file_path)
                workspace_dir = os.getcwd()
                app_dir = os.path.join(workspace_dir, "app")
                while True:
                    potential_loading = os.path.join(current_dir, "loading.py")
                    if os.path.exists(potential_loading):
                        loading_file = potential_loading
                        break
                    if current_dir == app_dir or current_dir == os.path.dirname(app_dir):
                        break
                    parent = os.path.dirname(current_dir)
                    if parent == current_dir:
                        break
                    current_dir = parent

            if loading_file:
                try:
                    loading_mod = load_route_module(loading_file, force_reload=self.server.dev_mode)
                    loading_func = getattr(loading_mod, "Loading", getattr(loading_mod, "loading", getattr(loading_mod, "default", None)))
                    if loading_func:
                        print(f"[PyNext Suspense] Found loading template: {loading_file}. Streaming HTML chunked...")
                        
                        # Send chunked response headers
                        self.send_response(200)
                        self.send_header("Content-Type", "text/html; charset=utf-8")
                        self.send_header("Transfer-Encoding", "chunked")
                        self.end_headers()
                        
                        def send_chunk(data_bytes):
                            if not data_bytes:
                                return
                            chunk_header = f"{len(data_bytes):x}\r\n".encode("utf-8")
                            self.wfile.write(chunk_header)
                            self.wfile.write(data_bytes)
                            self.wfile.write(b"\r\n")
                            self.wfile.flush()
                        
                        # Render shell layout with loading state inside the placeholder
                        start_render()
                        loading_el = loading_func()
                        
                        content = div(loading_el, id="pynext_suspense_placeholder")
                        
                        # Wrap in parent layouts
                        for layout_file in route.layout_files:
                            layout_mod = load_route_module(layout_file, force_reload=self.server.dev_mode)
                            layout_func = getattr(layout_mod, "Layout", getattr(layout_mod, "layout", getattr(layout_mod, "default", None)))
                            if layout_func:
                                slots = self.resolve_and_render_slots(layout_file, route, req)
                                import inspect
                                sig = inspect.signature(layout_func)
                                has_kwargs = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in sig.parameters.values())
                                if has_kwargs:
                                    content = layout_func(content, **slots)
                                else:
                                    valid_slots = {k: v for k, v in slots.items() if k in sig.parameters}
                                    content = layout_func(content, **valid_slots)
                                    
                        page_html = content.render() if hasattr(content, "render") else str(content)
                        
                        head_elements = collect_head_elements()
                        head_content = "".join(head_elements)
                        
                        script_injected = CLIENT_ROUTER_SCRIPT
                        if self.server.dev_mode:
                            script_injected += "\n" + HMR_SCRIPT
                            
                        if "<html" not in page_html.lower():
                            final_html = self.get_default_document(page_html, script_injected)
                        else:
                            body_start = page_html.find("<body")
                            if body_start != -1:
                                body_tag_end = page_html.find(">", body_start)
                                body_close = page_html.find("</body>", body_tag_end)
                                if body_close != -1:
                                    before_body = page_html[:body_tag_end + 1]
                                    body_content = page_html[body_tag_end + 1:body_close]
                                    after_body = page_html[body_close:]
                                    page_html = f'{before_body}<div id="__pynext">{body_content}</div>{after_body}'
                            
                            final_html = page_html
                            script_tag = f"<script>{script_injected}</script>"
                            if "</body>" in final_html:
                                final_html = final_html.replace("</body>", f"{script_tag}</body>", 1)
                            else:
                                final_html += script_tag
                                
                        if head_content:
                            final_html = final_html.replace("</head>", f"{head_content}</head>", 1)
                        if "/pynext-modules.css" not in final_html:
                            final_html = final_html.replace("</head>", '<link rel="stylesheet" href="/pynext-modules.css" /></head>', 1)
                        if "cdn.jsdelivr.net/npm/alpinejs" not in final_html:
                            final_html = final_html.replace("</head>", '<script src="https://cdn.jsdelivr.net/npm/alpinejs@3.x.x/dist/cdn.min.js" defer></script></head>', 1)
                            
                        # Send initial loading page chunk
                        send_chunk(final_html.encode("utf-8"))
                        
                        # Now perform the heavy synchronous page rendering
                        comp = self.run_ssr_compilation(route, req)
                        
                        # Store in cache if revalidate is active
                        if comp["revalidate"]:
                            self.server.isr_cache[cache_key] = {
                                **comp,
                                "last_built": time.time()
                            }
                            print(f"[PyNext ISR] (Suspense) Page cached: {req.path} (revalidate: {comp['revalidate']}s).")
                            
                        # Send template replacement chunk
                        final_inner_html = comp.get("inner_html", "")
                        
                        replace_chunk = f"""
<template id="pynext_final_content">
{final_inner_html}
</template>
<script>
(function() {{
    const placeholder = document.getElementById("pynext_suspense_placeholder");
    const template = document.getElementById("pynext_final_content");
    if (placeholder && template) {{
        placeholder.innerHTML = "";
        placeholder.appendChild(template.content.cloneNode(true));
        console.log("[PyNext Suspense] Loading complete. Replaced placeholder.");
    }}
}})();
</script>
"""
                        send_chunk(replace_chunk.encode("utf-8"))
                        
                        # Close HTTP chunked response
                        self.wfile.write(b"0\r\n\r\n")
                        self.wfile.flush()
                        return
                except Exception as e:
                    import traceback
                    traceback.print_exc()
                    print(f"[PyNext Suspense] Error during streaming: {e}")
                    try:
                        self.wfile.write(b"0\r\n\r\n")
                        self.wfile.flush()
                    except Exception:
                        pass
                    return

            # 2. Synchronous Render on first hit
            comp = self.run_ssr_compilation(route, req)

            # Store in cache if revalidate is active
            if comp["revalidate"]:
                self.server.isr_cache[cache_key] = {
                    **comp,
                    "last_built": time.time()
                }
                print(f"[PyNext ISR] Page cached: {req.path} (revalidate: {comp['revalidate']}s).")

            if is_data_req:
                res_data = {
                    "props": comp["props"],
                    "html": comp["html_payload"],
                    "title": comp["page_title"],
                    "head": comp["head_content"]
                }
                body_bytes = json.dumps(res_data).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(body_bytes)))
                self.end_headers()
                self.wfile.write(body_bytes)
                print(f"[PyNext] Serve Page Data JSON: {req.path} - 200 OK")
            else:
                html_bytes = comp["final_html"].encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(html_bytes)))
                self.end_headers()
                self.wfile.write(html_bytes)
                print(f"[PyNext] Render Page SSR: {req.path} - 200 OK")




            # 7. Write HTTP response
            html_bytes = final_html.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html_bytes)))
            self.end_headers()
            self.wfile.write(html_bytes)
            print(f"[PyNext] Render Page SSR: {req.path} - 200 OK")

        except Exception as e:
            import traceback
            traceback.print_exc()
            self.send_ssr_error(e)


    def get_default_document(self, page_html: str, hmr_script_content: str) -> str:
        """Returns standard HTML document shell fallback."""
        doc = html(
            head(
                meta(charset="utf-8"),
                meta(name="viewport", content="width=device-width, initial-scale=1.0"),
                title("PyNext Application"),
                link(rel="stylesheet", href="/global.css"),
                # Google Font: Outfit
                link(rel="preconnect", href="https://fonts.googleapis.com"),
                link(rel="preconnect", href="https://fonts.gstatic.com", crossOrigin="true"),
                link(href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap", rel="stylesheet"),
            ),
            body(
                div(page_html, id="__pynext"),
                script(hmr_script_content) if hmr_script_content else None
            )
        )
        return doc.render()

    def render_custom_error_page(self, status_code: int, error_exception: Exception = None) -> bool:
        """Attempts to render a custom error page (e.g. pages/404.py or pages/500.py)."""
        file_name = f"{status_code}.py"
        error_file = os.path.join(self.server.pages_dir, file_name)
        if not os.path.exists(error_file):
            return False
            
        try:
            mod = load_route_module(error_file, force_reload=self.server.dev_mode)
            page_func = getattr(mod, "Page", getattr(mod, "page", getattr(mod, "default", None)))
            if not page_func:
                return False

            props = {}
            props_func = getattr(mod, "get_server_side_props", getattr(mod, "get_static_props", None))
            if props_func:
                # Construct dummy request context
                req = PyNextRequest(
                    method="GET",
                    path=self.path,
                    headers={k: v for k, v in self.headers.items()},
                    query={},
                    body=b"",
                    params={}
                )
                context = {
                    "params": {},
                    "query": {},
                    "req": req,
                    "error": error_exception
                }
                props_res = props_func(context)
                if isinstance(props_res, dict):
                    props = props_res.get("props", props_res)

            start_render()
            page_element = page_func(**props)
            page_html = page_element.render() if isinstance(page_element, Element) else str(page_element)

            app_file = os.path.join(self.server.pages_dir, "_app.py")
            if os.path.exists(app_file):
                app_mod = load_route_module(app_file, force_reload=self.server.dev_mode)
                app_func = getattr(app_mod, "App", getattr(app_mod, "default", None))
                if app_func:
                    app_element = app_func(page_func, props)
                    page_html = app_element.render() if isinstance(app_element, Element) else str(app_element)

            head_elements = collect_head_elements()
            head_content = "".join(head_elements)

            script_injected = CLIENT_ROUTER_SCRIPT
            if self.server.dev_mode:
                script_injected += "\n" + HMR_SCRIPT

            doc_file = os.path.join(self.server.pages_dir, "_document.py")
            if os.path.exists(doc_file):
                doc_mod = load_route_module(doc_file, force_reload=self.server.dev_mode)
                doc_func = getattr(doc_mod, "Document", getattr(doc_mod, "default", None))
                if doc_func:
                    doc_element = doc_func(page_html, script_injected)
                    final_html = doc_element.render() if isinstance(doc_element, Element) else str(doc_element)
                else:
                    final_html = self.get_default_document(page_html, script_injected)
            else:
                final_html = self.get_default_document(page_html, script_injected)

            if head_content:
                final_html = final_html.replace("</head>", f"{head_content}</head>", 1)

            if "/pynext-modules.css" not in final_html:
                final_html = final_html.replace("</head>", '<link rel="stylesheet" href="/pynext-modules.css" /></head>', 1)

            # Automatically inject Alpine.js CDN script if not already referenced
            if "cdn.jsdelivr.net/npm/alpinejs" not in final_html:
                final_html = final_html.replace("</head>", '<script src="https://cdn.jsdelivr.net/npm/alpinejs@3.x.x/dist/cdn.min.js" defer></script></head>', 1)



            html_bytes = final_html.encode("utf-8")
            self.send_response(status_code)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html_bytes)))
            self.end_headers()
            self.wfile.write(html_bytes)
            return True
        except Exception as e:
            print(f"[PyNext] Failed to render custom {status_code} page: {e}")
            return False

    def send_ssr_error(self, e):
        """Displays error page in case SSR fails."""
        if self.render_custom_error_page(500, e):
            return
        import traceback
        tb = traceback.format_exc()
        error_html = html(
            head(
                title("SSR Error - PyNext"),
                style("""
                    body { font-family: system-ui, sans-serif; background: #0c0f16; color: #f43f5e; padding: 2rem; line-height: 1.5; }
                    .card { background: #1a1f2c; border-radius: 8px; padding: 2rem; border: 1px solid #e11d48; box-shadow: 0 4px 12px rgba(0,0,0,0.3); }
                    h1 { margin-top: 0; }
                    pre { background: #0d1117; padding: 1.5rem; border-radius: 6px; overflow-x: auto; color: #fda4af; font-family: monospace; font-size: 0.9rem; }
                """)
            ),
            body(
                div(
                    h1("Server-Side Rendering Error"),
                    p(f"An exception occurred during the execution of pages rendering:"),
                    pre(tb),
                    className="card"
                )
            )
        ).render()
        
        bytes_out = error_html.encode('utf-8')
        self.send_response(500)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(bytes_out)))
        self.end_headers()
        self.wfile.write(bytes_out)

    def send_404(self):
        """Sends a beautiful 404 page."""
        if self.render_custom_error_page(404):
            return
        not_found_html = html(
            head(
                title("404 Not Found - PyNext"),
                style("""
                    body { font-family: system-ui, sans-serif; background: #0c0f16; color: #94a3b8; display: flex; align-items: center; justify-content: center; height: 100vh; margin: 0; }
                    .card { text-align: center; background: #1e293b; padding: 3rem; border-radius: 12px; box-shadow: 0 10px 25px rgba(0,0,0,0.5); }
                    h1 { color: #f8fafc; font-size: 3rem; margin: 0 0 1rem 0; }
                    a { color: #38bdf8; text-decoration: none; font-weight: bold; border-bottom: 2px solid transparent; transition: border 0.2s; }
                    a:hover { border-color: #38bdf8; }
                """)
            ),
            body(
                div(
                    h1("404"),
                    p("The page or resource you are looking for could not be found."),
                    p(a("Go back home", href="/")),
                    className="card"
                )
            )
        ).render()
        bytes_out = not_found_html.encode('utf-8')
        self.send_response(404)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(bytes_out)))
        self.end_headers()
        self.wfile.write(bytes_out)


def load_env_files(workspace_dir: str):
    """
    Loads environment variables from .env and .env.local if present in the workspace directory.
    """
    for filename in (".env", ".env.local"):
        path = os.path.join(workspace_dir, filename)
        if os.path.exists(path):
            print(f"[PyNext] Loading environment variables from {filename}")
            try:
                with open(path, "r", encoding="utf-8") as f:
                    for line in f:
                        line = line.strip()
                        if not line or line.startswith("#"):
                            continue
                        if "=" in line:
                            k, v = line.split("=", 1)
                            k = k.strip()
                            v = v.strip().strip("'\"")
                            os.environ[k] = v
            except Exception as e:
                print(f"[PyNext] Warning: Failed to load {filename}: {e}")


def load_pynext_config(workspace_dir: str) -> Dict[str, Any]:
    """
    Loads configuration from pynext.config.py if present in the workspace root.
    """
    config_file = os.path.join(workspace_dir, "pynext.config.py")
    config = {
        "redirects": [],
        "rewrites": [],
        "i18n": {}
    }
    if os.path.exists(config_file):
        try:
            mod = load_route_module(config_file, force_reload=True)
            redirects_func = getattr(mod, "redirects", None)
            if redirects_func:
                config["redirects"] = redirects_func()
            rewrites_func = getattr(mod, "rewrites", None)
            if rewrites_func:
                config["rewrites"] = rewrites_func()
            i18n_func = getattr(mod, "i18n", None)
            if i18n_func:
                config["i18n"] = i18n_func()
            print(f"[PyNext] Loaded config: {len(config['redirects'])} redirects, {len(config['rewrites'])} rewrites, i18n={config['i18n']}")
        except Exception as e:
            print(f"[PyNext] Warning: Failed to load pynext.config.py: {e}")
    return config

    return config


def start_server(host: str = "127.0.0.1", port: int = 3000, dev_mode: bool = True):
    """
    Initializes and starts the PyNext HTTP server.
    If dev_mode is active, starts background file watchers for live reloads.
    """
    workspace_dir = os.getcwd()
    load_env_files(workspace_dir)
    pages_dir = os.path.join(workspace_dir, "pages")
    public_dir = os.path.join(workspace_dir, "public")

    # Ensure essential directories exist
    os.makedirs(pages_dir, exist_ok=True)
    os.makedirs(public_dir, exist_ok=True)

    print("="*60)
    print(f"Starting PyNext Server in {'DEVELOPMENT' if dev_mode else 'PRODUCTION'} mode")
    print(f"Pages root:  {pages_dir}")
    print(f"Public root: {public_dir}")
    print(f"URL:         http://{host}:{port}")
    print("="*60)

    # Initialize Server state
    server = ThreadingHTTPServer((host, port), PyNextRequestHandler)
    server.dev_mode = dev_mode
    server.pages_dir = pages_dir
    server.public_dir = public_dir
    server.dist_dir = os.path.join(workspace_dir, "dist")
    server.pynext_config = load_pynext_config(workspace_dir)
    server.hmr_manager = HMRManager()
    
    # Pre-resolve routes initially
    server.routes = resolve_routes(pages_dir)

    def reload_routes_callback():
        print("[PyNext] File modification detected. Re-evaluating routing configuration...")
        try:
            resolved = resolve_routes(pages_dir)
            # Pre-compile/load all pages to trigger any import/syntax failures immediately
            for r in resolved:
                load_route_module(r.file_path, force_reload=True)
            
            # If clean: update server routes and trigger browser reload (clear error status)
            server.routes = resolved
            if server.dev_mode:
                server.hmr_manager.trigger_reload()
        except Exception as e:
            import traceback
            tb = traceback.format_exc()
            
            # Parse offending file from traceback
            offending_file = None
            for line in reversed(tb.splitlines()):
                if 'File "' in line and '.py", line' in line:
                    parts = line.split('"')
                    if len(parts) >= 2:
                        offending_file = parts[1]
                        break
            if not offending_file:
                offending_file = "Unknown Page Route"
                
            rel_file = os.path.relpath(offending_file, workspace_dir).replace("\\", "/") if os.path.isabs(offending_file) else offending_file
            print(f"\033[91m[PyNext Error] Compile failure inside {rel_file}: {e}\033[0m")
            if server.dev_mode:
                server.hmr_manager.trigger_error(str(e), rel_file, tb)

    if dev_mode:
        # Start file watching thread
        watcher = FileWatcher(
            watch_dirs=[pages_dir, public_dir],
            callback=reload_routes_callback,
            interval=0.5
        )
        watcher.start()
        print("[PyNext HMR] File watcher running...")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping PyNext server...")
        server.server_close()
        print("PyNext server stopped.")
