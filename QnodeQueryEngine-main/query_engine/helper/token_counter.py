"""
Qiri.ai. Copyright (c) 2024. All rights reserved.
"""
import litellm
import logging
import threading
from functools import wraps
from query_engine.data_modeling.qnodeDataFields import QnodeOutput

logger = logging.getLogger(__name__)

# Thread-local storage for token usage
_thread_local = threading.local()

def initialize_token_counter():
    """Initialize the token counter if it doesn't exist yet for this thread."""
    thread_id = threading.get_ident()
    has_token = hasattr(_thread_local, 'token_usage')
    logger.debug(f"Thread {thread_id}: has token_usage = {has_token}")
    if not has_token:
        _thread_local.token_usage = {
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "total_tokens": 0,
        }
        logger.debug(f"Thread {thread_id}: Initialized new token counter")
    else:
        logger.debug(f"Thread {thread_id}: Existing token usage: {_thread_local.token_usage}")

def get_token_usage():
    #initialize_token_counter()
    return _thread_local.token_usage.copy()

def reset_token_counter():
    """Reset the token counter for the current thread."""
    if hasattr(_thread_local, 'token_usage'):
        delattr(_thread_local, 'token_usage')

def count_tokens():
    """Decorator to count the number of tokens in a function.
    This accumulates token usage across multiple function calls in the same thread."""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Initialize token usage counter if it doesn't exist yet
            initialize_token_counter()

            # Store original litellm.completion and litellm.embedding functions
            original_completion = litellm.completion
            original_embedding = litellm.embedding

            # Wrap litellm.completion to capture token usage
            @wraps(original_completion)
            def wrapped_completion(*c_args, **c_kwargs):
                result = original_completion(*c_args, **c_kwargs)
                # Extract token usage from the result
                if hasattr(result, 'usage') and result.usage:
                    _thread_local.token_usage['prompt_tokens'] += result.usage['prompt_tokens']
                    _thread_local.token_usage['completion_tokens'] += result.usage['completion_tokens']
                    _thread_local.token_usage['total_tokens'] += result.usage['total_tokens']
                return result
            
            # Wrap litellm.embedding to capture token usage
            @wraps(original_embedding)
            def wrapped_embedding(*e_args, **e_kwargs):
                result = original_embedding(*e_args, **e_kwargs)
                # Extract token usage from the result
                if hasattr(result, 'usage') and result.usage:
                    _thread_local.token_usage['prompt_tokens'] += result.usage['prompt_tokens']
                    _thread_local.token_usage['completion_tokens'] += result.usage['completion_tokens']
                    _thread_local.token_usage['total_tokens'] += result.usage['total_tokens']
                return result
            
            # Replace litellm.completion and litellm.embedding with the wrapped versions
            litellm.completion = wrapped_completion
            litellm.embedding = wrapped_embedding
            
            try:
                result = func(*args, **kwargs)
                return result
            finally:
                # Restore original litellm.completion and litellm.embedding functions
                litellm.completion = original_completion
                litellm.embedding = original_embedding
            
        return wrapper
    return decorator

def with_token_usage():
    """
    Decorator to add token usage to the final API response.
    This should be used on the API endpoint function that returns the final result.
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            try:
                result = func(*args, **kwargs)
                
                # Add token usage to the response
                if hasattr(result, 'dict') and callable(result.dict):
                    # For pydantic models
                    result_dict = result.model_dump()
                    result_dict['token_usage'] = get_token_usage()
                    # Create a new instance with token_usage
                    return QnodeOutput(**result_dict)
                else:
                    logger.warning("Result is not a Pydantic model, can't attach token usage")
                    return result
            finally:
                # Reset token counter after completing the API call
                reset_token_counter()
        return wrapper
    return decorator