from fastapi import Request, HTTPException
from threading import Lock
import time

class RateLimiter:
    def __init__(self, requests_limit: int, time_window: int):
        self.requests_limit = requests_limit
        self.time_window = time_window
        self.request_counters = {}
        self.lock = Lock()
    def __call__(self, request: Request):
        client_ip = request.client.host if request.client else "unknown"
        route_path = request.url.path
        current_time = time.monotonic()
        key = f"{client_ip}:{request.method}:{route_path}"
        with self.lock:
            for k in list(self.request_counters.keys()):
                if current_time - self.request_counters[k]["timestamp"] >= self.time_window:
                    self.request_counters.pop(k)
            if key not in self.request_counters:
                self.request_counters[key] = {
                    "timestamp": current_time,
                    "count": 1
                }
            elif self.request_counters[key]["count"] >= self.requests_limit:
                raise HTTPException(
                    status_code=429,
                    detail="Too Many Requests"
                )
            else:
                self.request_counters[key]["count"] += 1
        return True