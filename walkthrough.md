# PyNext Walkthrough: A Full-Stack Next.js-Like Python Framework

We have successfully designed, built, and verified **PyNext** — a full-stack Python framework inspired by Next.js. PyNext includes a React-like component system, file-based routing, server-side rendering (SSR), static site generation (SSG), dynamic API routes, hot reload (HMR) server, client-side SPA routing, and 8 advanced Next.js equivalent architectures.

## Core Features Architecture

### 1. React-like Component System ([html.py](file:///c:/Users/user/Desktop/pynext/pynext/html.py))
- Translates nested python calls (e.g., `div(h1("Title"))`) directly into compliant HTML string structures.
- Handles lists, nested component functions, conditional rendering, and self-closing tags.
- Maps JSX/React-like attributes (e.g., `className` to `class`, `htmlFor` to `for`, and `charSet` to `charset`).

### 2. File-Based Routing ([routing.py](file:///c:/Users/user/Desktop/pynext/pynext/routing.py))
- Scans `pages/` and `app/` recursively for python scripts.
- Matches routes dynamically, sorting static paths before dynamic ones.
- Handles nested folders and dynamic segment parameters like `/posts/[id]` -> `/posts/:id`.
- Automatically ignores parallel routing slot folders (starting with `@`) as standard routes.

### 3. HMR & SSR Server ([server.py](file:///c:/Users/user/Desktop/pynext/pynext/server.py))
- **SSR Execution**: Injects route parameters into `get_server_side_props(context)`, loads page components with fresh props, and renders the layout.
- **Backend API Routes**: Resolves HTTP requests under `/api/` (query parsing, body JSON decoding) and yields clean JSON responses.
- **HMR Live Reloader**: Watches file alterations inside `pages/` and `public/` in a background thread, notifying open browser tabs through EventSource Server-Sent Events (SSE).
- **Layout Wrappers**: Incorporates Custom App (`_app.py`) and HTML Document (`_document.py`) custom configurations.

### 4. Static Compiler ([builder.py](file:///c:/Users/user/Desktop/pynext/pynext/builder.py))
- Pre-compiles static and dynamic SSG pages using `get_static_props` and `get_static_paths`.
- Emits flat files into `dist/` directory (e.g. `dist/about.html`, `dist/posts/42.html`).
- Copies assets from `public/` into the static compiler destination.

### 5. CLI Interface ([cli.py](file:///c:/Users/user/Desktop/pynext/pynext/cli.py))
- `python -m pynext dev` — Runs the live development server with Hot Reload.
- `python -m pynext build` — Runs the static SSG compiler.
- `python -m pynext start` — Runs the production server (serves SSR routes, APIs, and prebuilt `dist/` pages).

---

## Next.js Advanced Feature Parity Implementations

### 1. Client-Side Reactivity (`useState` & Alpine.js Entegrasyonu)
- Alpine.js CDN automatically injected into the default page template.
- Implemented `useState` and `StateVar` wrapper in [html.py](file:///c:/Users/user/Desktop/pynext/pynext/html.py#L306) to let developers define client-side state reactively in pure Python.
- Unpacks `x-data` bindings onto HTML elements for native reactive state.

### 2. RSC `"use client"` Directive Scanning
- Automatically parses the first 5 lines of the page file.
- If `"use client"` is detected, the framework hydrates the client component by injecting hydration console logging scripts.

### 3. Image Optimization Component (`Image` Bileşeni)
- Custom `Image` component defined in [image.py](file:///c:/Users/user/Desktop/pynext/pynext/image.py).
- Downscales and recompresses local graphic assets to WebP format inside `/public/optimized/` using `Pillow`, with a clean fallback to original source tags if `Pillow` is missing.

### 4. Incremental Static Regeneration (ISR)
- Extracts `revalidate` age rules from page properties.
- Implemented stale-while-revalidate background rendering thread inside `execute_ssr` to trigger async SSG re-compiles while immediately serving cached contents.

### 5. Parallel Routes (`@folder` Slot Mapping)
- Ignores folder paths prefixed with `@` in route listing.
- Resolves slots from child slot files (`page.py`, `default.py`) during App Router compilation.
- Inspects layout signature dynamically, passing page slots as slot parameters (e.g., `layout_func(content, analytics=analytics_html)`).

### 6. Local Font Optimization (`GoogleFont` Eşdeğeri)
- Local font optimization helper in [font.py](file:///c:/Users/user/Desktop/pynext/pynext/font.py).
- Downloads remote Google Font stylesheet CSS and `.woff2` font files to `public/fonts/` at compile-time or request-time, rewriting CSS url links to point locally to avoid CLS (Cumulative Layout Shift) and roundtrip delays.

### 7. Intersection Link Prefetching
- Implemented dynamic prefetching inside the client router script (`CLIENT_ROUTER_SCRIPT`).
- Integrates `IntersectionObserver` to track viewport link cards and fetches target data `_pynext_data=1` JSON payloads asynchronously in the background.
- Employs a local memory cache Map to instantly render transitions without extra network latency.

### 8. HTML Streaming & Suspense (`loading.py` Desteği)
- Detects the existence of `loading.py` for App Router pages.
- Instantly streams the layout wrapper shell with a `loading.py` spinner component using HTTP `Transfer-Encoding: chunked` streaming.
- Performs page data compilation synchronously, and streams a template swap script to replace the loading placeholder element with actual page content.

---

## Visual Verification & Screenshots

Here is the visual validation of the advanced features running on `http://127.0.0.1:3000/app_test/nested`:

````carousel
![1. HTML Streaming Initial Loading State](C:\Users\user\.gemini\antigravity-ide\brain\81375e25-830d-4e95-a903-970673430024\loading_state_reload_1781080331527.png)
<!-- slide -->
![2. Final Loaded Page with Nested Layout and Parallel Analytics Slot](C:\Users\user\.gemini\antigravity-ide\brain\81375e25-830d-4e95-a903-970673430024\final_page_state_1781080289880.png)
<!-- slide -->
![3. Browser Console Logs confirming Router Prefetch and Suspense hydration](C:\Users\user\.gemini\antigravity-ide\brain\81375e25-830d-4e95-a903-970673430024\loading_state_attempt2_1781080183594.png)
````

### Browser Testing Session Recording
A recording of the browser subagent executing the verification flow for Streaming, Parallel routes, and Font localization is embedded below:
![Verification Session Video](C:\Users\user\.gemini\antigravity-ide\brain\81375e25-830d-4e95-a903-970673430024\streaming_and_parallel_routes_demo_1781080139092.webp)
