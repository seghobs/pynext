def handler(req, res):
    """
    Test API for cookies and Next.js-like response helper.
    """
    # Read cookie
    my_cookie = req.cookies.get("pynext_test_cookie", "Not Found")
    
    # Send Next.js style status and json response
    res.status(200).json({
        "status": "success",
        "cookie_read": my_cookie,
        "message": "Next.js style response helper works perfectly!"
    })
