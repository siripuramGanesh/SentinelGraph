import time
import functools
import uuid

def trace(route: str = ""):
    """Minimal trace decorator (replace with Langfuse later)."""
    def _wrap(fn):
        @functools.wraps(fn)
        async def _inner(*args, **kwargs):
            start = time.time()
            try:
                res = await fn(*args, **kwargs)
                return res
            finally:
                dur = int((time.time() - start)*1000)
                print(f"TRACE route={route} duration_ms={dur} trace_id={uuid.uuid4()}")
        return _inner
    return _wrap
