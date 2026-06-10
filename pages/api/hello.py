def handler(req):
    """
    Handles API requests at /api/hello.
    Looks for a 'name' query parameter and returns a JSON greeting.
    """
    name = req.query.get("name", "World")
    return {
        "message": f"Hello, {name}!",
        "framework": "PyNext",
        "language": "Python",
        "status": "success"
    }
