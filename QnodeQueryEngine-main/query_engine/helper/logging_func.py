"""
Qiri.ai. Copyright (c) 2024. All rights reserved.
"""
import logging
import time
from functools import wraps

logger = logging.getLogger(__name__)

def log_task(start_msg: str, end_msg: str):
    """Decorator to log the execution time of a function."""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            logger.info(start_msg)
            start_time = time.time()
            result = func(*args, **kwargs)
            end_time = time.time()
            logger.info(f"{end_msg}. ({end_time - start_time:.2f} seconds)")
            return result
        return wrapper
    return decorator