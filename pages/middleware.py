def middleware(req):
    """
    Example PyNext middleware. Runs before every page or API request.
    """
    print(f"[Middleware] Path: {req.path}, Method: {req.method}")
    
    # Example 1: Intercept a secret route and redirect to index (send custom response)
    if req.path == "/secret":
        print("[Middleware] Blocking secret path, redirecting...")
        # Redirect by setting location header and status code 307
        return "", 307, {"Location": "/"}
        
    # Example 2: Add custom headers dynamically
    req.headers["x-pynext-middleware-processed"] = "true"
    
    # Return None to continue to the actual route handler
    return None
