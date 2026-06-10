import os
import re
import sys
import importlib.util
from typing import Dict, Any, Optional, Tuple, List

class Route:
    """
    Represents a file-based route in PyNext.
    """
    def __init__(self, file_path: str, url_pattern: str, regex_pattern: str, is_api: bool, param_names: List[str], catch_all_params: List[str] = None, layout_files: List[str] = None, is_app_router: bool = False):
        self.file_path = os.path.abspath(file_path)
        self.url_pattern = url_pattern
        self.regex = re.compile(regex_pattern)
        self.is_api = is_api
        self.param_names = param_names
        self.catch_all_params = catch_all_params or []
        self.layout_files = layout_files or []
        self.is_app_router = is_app_router

    def match(self, path: str) -> Optional[Dict[str, Any]]:
        """
        Checks if the request path matches this route.
        Returns a dictionary of route parameters if matched, otherwise None.
        """
        # Ensure path starts with / and clean duplicate slashes
        clean_path = "/" + "/".join([s for s in path.split("/") if s])
        m = self.regex.match(clean_path)
        if m:
            params = m.groupdict()
            # If any param is a catch-all, convert it to a list of path segments
            for k, v in params.items():
                if k in self.catch_all_params:
                    params[k] = [s for s in v.split("/") if s]
            return params
        return None

    def __repr__(self):
        return f"Route({self.url_pattern} -> {os.path.basename(self.file_path)}, API={self.is_api}, AppRouter={self.is_app_router})"


def resolve_routes(pages_dir: str) -> List[Route]:
    """
    Scans pages and app directories recursively and builds a list of Route objects.
    Static routes are sorted to have precedence over dynamic ones.
    """
    routes = []
    
    # 1. Process Pages Router
    if os.path.exists(pages_dir):
        pages_dir = os.path.abspath(pages_dir)
        for root, _, files in os.walk(pages_dir):
            for file in files:
                if not file.endswith(".py"):
                    continue
                if file.startswith("_"):
                    # Ignore custom layouts/documents like _app.py, _document.py
                    continue

                full_path = os.path.join(root, file)
                # Find path relative to pages_dir and use forward slashes
                rel_path = os.path.relpath(full_path, pages_dir).replace("\\", "/")
                
                # Strip file extension
                path_no_ext = os.path.splitext(rel_path)[0]
                
                # Split into segments to parse dynamic variables
                segments = path_no_ext.split("/")
                
                # If the last segment is 'index', remove it to bind to directory root
                if segments[-1] == "index":
                    segments.pop()
                    
                regex_segments = []
                param_names = []
                catch_all_params = []
                
                for seg in segments:
                    if not seg:
                        continue
                    if seg.startswith("[...") and seg.endswith("]"):
                        param_name = seg[4:-1]
                        regex_segments.append(f"(?P<{param_name}>.+)")
                        param_names.append(param_name)
                        catch_all_params.append(param_name)
                    elif seg.startswith("[") and seg.endswith("]"):
                        param_name = seg[1:-1]
                        regex_segments.append(f"(?P<{param_name}>[^/]+)")
                        param_names.append(param_name)
                    else:
                        regex_segments.append(re.escape(seg))
                
                url_path = "/" + "/".join(segments)
                regex_pattern = "^/" + "/".join(regex_segments) + "$"
                
                # API routes start with api/ or are the api segment itself
                is_api = path_no_ext.startswith("api/") or path_no_ext == "api"
                
                routes.append(Route(
                    file_path=full_path,
                    url_pattern=url_path,
                    regex_pattern=regex_pattern,
                    is_api=is_api,
                    param_names=param_names,
                    catch_all_params=catch_all_params,
                    layout_files=[],
                    is_app_router=False
                ))

    # 2. Process App Router
    workspace_dir = os.path.dirname(os.path.abspath(pages_dir))
    app_dir = os.path.join(workspace_dir, "app")
    if os.path.exists(app_dir):
        app_dir = os.path.abspath(app_dir)
        for root, _, files in os.walk(app_dir):
            for file in files:
                if file not in ("page.py", "route.py"):
                    continue

                full_path = os.path.join(root, file)
                rel_path = os.path.relpath(root, app_dir).replace("\\", "/")
                
                # Parallel routing slots (folders starting with @) should not be registered as page routes
                if any(seg.startswith("@") for seg in rel_path.split("/")):
                    continue
                
                if rel_path == ".":
                    segments = []
                else:
                    segments = rel_path.split("/")

                regex_segments = []
                param_names = []
                catch_all_params = []
                
                for seg in segments:
                    if not seg:
                        continue
                    if seg.startswith("[...") and seg.endswith("]"):
                        param_name = seg[4:-1]
                        regex_segments.append(f"(?P<{param_name}>.+)")
                        param_names.append(param_name)
                        catch_all_params.append(param_name)
                    elif seg.startswith("[") and seg.endswith("]"):
                        param_name = seg[1:-1]
                        regex_segments.append(f"(?P<{param_name}>[^/]+)")
                        param_names.append(param_name)
                    else:
                        regex_segments.append(re.escape(seg))
                
                url_path = "/" + "/".join(segments)
                regex_pattern = "^/" + "/".join(regex_segments) + "$"
                
                is_api = (file == "route.py")
                
                # Determine parent layouts for Page routes (App Router)
                layout_files = []
                if not is_api:
                    current_dir = os.path.abspath(root)
                    while True:
                        potential_layout = os.path.join(current_dir, "layout.py")
                        if os.path.exists(potential_layout):
                            layout_files.append(potential_layout)
                        if current_dir == app_dir:
                            break
                        parent = os.path.dirname(current_dir)
                        if parent == current_dir:
                            break
                        current_dir = parent
                
                routes.append(Route(
                    file_path=full_path,
                    url_pattern=url_path,
                    regex_pattern=regex_pattern,
                    is_api=is_api,
                    param_names=param_names,
                    catch_all_params=catch_all_params,
                    layout_files=layout_files,
                    is_app_router=True
                ))


    # Sorting algorithm:
    # 1. We want routes with more static segments to have higher priority than dynamic segments.
    # 2. Score each segment: 1 for static, 0 for dynamic, -1 for catch-all.
    # 3. Sort descending, so Route with score (1, 1) goes before (1, 0), and (1, 0) before (1, -1).
    def route_sort_key(route: Route):
        parts = [p for p in route.url_pattern.split("/") if p]
        score = []
        for part in parts:
            if part.startswith("[...") and part.endswith("]"):
                score.append(-1) # Catch-all segment
            elif part.startswith("[") and part.endswith("]"):
                score.append(0)  # Dynamic segment
            else:
                score.append(1)  # Static segment
        return score

    routes.sort(key=route_sort_key, reverse=True)
    return routes


# Keep a cache of loaded modules in production mode to avoid repeated imports
_module_cache = {}

def load_route_module(file_path: str, force_reload: bool = False):
    """
    Imports and loads a Python route file as a module.
    If force_reload is True (development mode), the module is reloaded
    from source to reflect updates.
    """
    file_path = os.path.abspath(file_path)
    
    if not force_reload and file_path in _module_cache:
        return _module_cache[file_path]

    # Generate a unique module name based on path hash
    module_name = f"pynext_route_{hash(file_path) & 0xffffffff}"
    
    # Remove from sys.modules if it was previously loaded
    if module_name in sys.modules:
        del sys.modules[module_name]

    spec = importlib.util.spec_from_file_location(module_name, file_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not load module specification for file: {file_path}")

    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    
    try:
        spec.loader.exec_module(module)
    except Exception as e:
        # Clean up sys.modules if execution failed
        if module_name in sys.modules:
            del sys.modules[module_name]
        raise e

    _module_cache[file_path] = module
    return module
