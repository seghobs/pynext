# PyNext Walkthrough: A Full-Stack Next.js-Like Python Framework

We have successfully designed, built, and verified **PyNext** — a full-stack Python framework inspired by Next.js. PyNext includes a React-like component system, file-based routing, server-side rendering (SSR), static site generation (SSG), dynamic API routes, and a hot reload (HMR) server.

## Features Implemented & Verified

### 1. React-like Component System ([html.py](file:///c:/Users/user/Desktop/pynext/pynext/html.py))
- Translates nested python calls (e.g., `div(h1("Title"))`) directly into compliant HTML string structures.
- Handles lists, nested component functions, conditional rendering, and self-closing tags.
- Maps JSX/React-like attributes (e.g., `className` to `class`, `htmlFor` to `for`, and `charSet` to `charset`).

### 2. File-Based routing ([routing.py](file:///c:/Users/user/Desktop/pynext/pynext/routing.py))
- Scans `pages/` recursively for python scripts.
- Matches routes dynamically, sorting static paths before dynamic ones.
- Handles nested folders and dynamic segment parameters like `/posts/[id]` -> `/posts/:id`.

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

## Visual Verification & Screenshots

Here is the visual validation of the PyNext application running in development mode on `http://127.0.0.1:3000`:

````carousel
![1. PyNext Home Page (SSR System Monitor)](C:\Users\user\.gemini\antigravity-ide\brain\b2955b16-d80c-4746-a686-005fe77015bc\home_page_1781017497930.png)
<!-- slide -->
![2. Updated Redesigned About Page](C:\Users\user\.gemini\antigravity-ide\brain\b2955b16-d80c-4746-a686-005fe77015bc\about_page_success_1781017809388.png)
<!-- slide -->
![3. Next.js-style HMR Compile Error Overlay](C:\Users\user\.gemini\antigravity-ide\brain\b2955b16-d80c-4746-a686-005fe77015bc\compilation_error_overlay_1781017786959.png)
<!-- slide -->
![4. Dynamic Routing Parameter Resolution](C:\Users\user\.gemini\antigravity-ide\brain\b2955b16-d80c-4746-a686-005fe77015bc\dynamic_route_page_1781017511145.png)
<!-- slide -->
![5. Backend JSON API Endpoint Stats](C:\Users\user\.gemini\antigravity-ide\brain\b2955b16-d80c-4746-a686-005fe77015bc\api_stats_json_1781017526071.png)
````

### Browser Testing Session Recording
A recording of the browser subagent executing the verification flow can be found below:
![Verification Session Video](C:\Users\user\.gemini\antigravity-ide\brain\b2955b16-d80c-4746-a686-005fe77015bc\pynext_verification_1781017471863.webp)

---

## About Page Redesign (High-Fidelity UI)

We redesigned the About page to present a stunning and modern developer experience:
- Created a grid container displaying inline custom SVG tags (rocket, code, map, fire).
- Embedded glowing radial background elements creating indigo/violet ambient illumination.
- Set up a dominant wide introduction card mapping the page compilation pipelines, alongside individual item details.

---

## Next.js-Like Live Build Error Indicator & Overlay

We implemented a floating warning overlay system matching Next.js HMR feedback:
1. **Compilation Interception**: During watch checks, if any module fails to compile, the server catches the exception and broadcasts a `pynext_error` event containing metadata (message, file location, stack trace).
2. **Warning Badge**: Tarayıcı ekranının sol alt köşesinde yanıp sönen kırmızı bir `⚠️` butonu belirir. Bu buton hata düzeltilmeden kaybolmaz.
3. **Full Overlay**: Clicking the badge displays a fullscreen modal overlay displaying the offending file name, detailed compile failure string, and stack trace.
4. **Auto-dismissal**: Once the developer fixes the syntax bug on disk, the reloader re-compiles cleanly, triggers `reload`, and re-loads the browser automatically, wiping away the error display!

### Error Overlay Verification Recording
A video showing the compile failure injection and the badge overlay expanding is shown below:
![Error Injection Test Video](C:\Users\user\.gemini\antigravity-ide\brain\b2955b16-d80c-4746-a686-005fe77015bc\error_overlay_test_1781017775755.webp)

### Error Clearing Verification Recording
A video showing HMR automatically clearing the error overlay when syntax is corrected is shown below:
![Error Cleared Test Video](C:\Users\user\.gemini\antigravity-ide\brain\b2955b16-d80c-4746-a686-005fe77015bc\error_cleared_test_1781017799592.webp)
