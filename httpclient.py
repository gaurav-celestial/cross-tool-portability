import functools
import logging
import random
import time
from collections.abc import Callable
from typing import ParamSpec, TypeVar

import requests


P = ParamSpec("P")
R = TypeVar("R")
logger = logging.getLogger(__name__)


def retry_with_backoff(
    max_attempts: int = 3, base_delay: float = 0.5
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Retry transient HTTP failures with jittered exponential backoff."""
    if max_attempts < 1:
        raise ValueError("max_attempts must be at least 1")
    if base_delay < 0:
        raise ValueError("base_delay must not be negative")

    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except (
                    requests.exceptions.Timeout,
                    requests.exceptions.ConnectionError,
                ) as error:
                    reason = str(error) or error.__class__.__name__
                    if attempt == max_attempts:
                        raise
                except requests.exceptions.HTTPError as error:
                    status_code = (
                        error.response.status_code
                        if error.response is not None
                        else None
                    )
                    if status_code not in {429, 502, 503, 504}:
                        raise
                    reason = f"HTTP {status_code}"
                    if attempt == max_attempts:
                        raise

                delay = random.uniform(0, base_delay * (2 ** (attempt - 1)))
                logger.warning(
                    "Retrying %s (attempt %d/%d) in %.2fs: %s",
                    func.__name__,
                    attempt + 1,
                    max_attempts,
                    delay,
                    reason,
                )
                time.sleep(delay)

            raise RuntimeError("retry loop exited unexpectedly")

        return wrapper

    return decorator


@retry_with_backoff()
def fetch_json(url: str) -> dict:
    """Fetch JSON, retrying transient failures with jittered backoff."""
    response = requests.get(url, timeout=5)
    response.raise_for_status()
    return response.json()
