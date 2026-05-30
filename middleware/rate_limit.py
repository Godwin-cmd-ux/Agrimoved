"""Small in-memory rate limiter for low-volume demo deployments."""

from collections import defaultdict, deque
from datetime import UTC, datetime, timedelta
from functools import wraps

from flask import jsonify, request

_BUCKETS = defaultdict(deque)


def rate_limit(limit=60, window_seconds=60):
    """Limit requests by remote address for sensitive endpoints."""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            key = request.remote_addr or "unknown"
            now = datetime.now(UTC)
            window = timedelta(seconds=window_seconds)
            bucket = _BUCKETS[(key, f.__name__)]
            while bucket and now - bucket[0] > window:
                bucket.popleft()
            if len(bucket) >= limit:
                return jsonify({"error": "Too many requests"}), 429
            bucket.append(now)
            return f(*args, **kwargs)

        return decorated_function

    return decorator
