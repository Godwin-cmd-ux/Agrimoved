"""Small in-memory rate limiter for lightweight API protection."""
from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone
from functools import wraps
from flask import jsonify, request
_BUCKETS=defaultdict(deque)
def rate_limit(max_requests: int=60, window_seconds: int=60):
    """Limit calls per remote address within a rolling window."""
    def decorator(f):
        @wraps(f)
        def wrapped(*args, **kwargs):
            key=request.remote_addr or 'unknown'; now=datetime.now(timezone.utc); bucket=_BUCKETS[key]
            while bucket and bucket[0] < now - timedelta(seconds=window_seconds): bucket.popleft()
            if len(bucket) >= max_requests: return jsonify({'error': 'Rate limit exceeded'}), 429
            bucket.append(now); return f(*args, **kwargs)
        return wrapped
    return decorator
