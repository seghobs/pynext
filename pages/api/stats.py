import platform
import os
import sys
import time
from datetime import datetime

# Server load timestamp
START_TIME = time.time()

def handler(req):
    """
    Handles API requests at /api/stats.
    Returns detailed server runtime statistics in JSON format.
    """
    uptime = time.time() - START_TIME
    
    return {
        "status": "online",
        "timestamp": datetime.now().isoformat(),
        "framework": {
            "name": "PyNext",
            "version": "1.0.0",
            "inspiration": "Next.js Pages Router"
        },
        "environment": {
            "python_version": sys.version,
            "os": platform.platform(),
            "cpu_cores": os.cpu_count() or 1,
            "process_id": os.getpid()
        },
        "metrics": {
            "uptime_seconds": round(uptime, 2),
            "uptime_formatted": f"{int(uptime // 60)}m {int(uptime % 60)}s"
        },
        "request": {
            "method": req.method,
            "query_params": req.query,
            "headers": req.headers
        }
    }
