# utils/retry.py
import time
import logging

logger = logging.getLogger(__name__)


def retry(times=3, backoff=1.0, exceptions=(Exception,)):
    def decorator(fn):
        def wrapper(*args, **kwargs):
            last_exc = None
            for i in range(1, times + 1):
                try:
                    return fn(*args, **kwargs)
                except exceptions as e:
                    last_exc = e
                    logger.warning("Retry %s/%s for %s due to: %s", i, times, fn.__name__, e)
                    time.sleep(backoff * i)
            logger.error("Function %s failed after %s attempts: %s", fn.__name__, times, last_exc)
            raise last_exc
        return wrapper
    return decorator
