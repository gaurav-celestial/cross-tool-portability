import logging
import random
import time
from functools import wraps
from typing import Any, Callable, TypeVar, cast

import requests

F = TypeVar("F", bound=Callable[..., Any])

logger = logging.getLogger(__name__)


def retry_with_backoff(
    max_attempts: int = 3, base_delay: float = 0.5
) -> Callable[[F], F]:
    """Retry timed-out and selected transient HTTP requests with jittered backoff."""
    if max_attempts < 1:
        raise ValueError("max_attempts must be at least 1")
    if base_delay < 0:
        raise ValueError("base_delay cannot be negative")

    def decorator(func: F) -> F:
        @wraps(func)
        def wrapped(*args: Any, **kwargs: Any) -> Any:
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except requests.RequestException as error:
                    status_code = (
                        error.response.status_code
                        if isinstance(error, requests.HTTPError)
                        and error.response is not None
                        else None
                    )
                    retryable = isinstance(error, requests.Timeout) or (
                        status_code in (429, 502, 503, 504)
                    )
                    if not retryable or attempt == max_attempts:
                        logger.error(
                            "HTTP request failed on attempt %d/%d: %s",
                            attempt,
                            max_attempts,
                            error,
                        )
                        raise

                    delay = random.uniform(0, base_delay * (2 ** (attempt - 1)))
                    logger.warning(
                        "Retrying HTTP request after attempt %d/%d in %.2f seconds: %s",
                        attempt,
                        max_attempts,
                        delay,
                        error,
                    )
                    time.sleep(delay)
            raise RuntimeError("HTTP retry loop exited unexpectedly")

        return cast(F, wrapped)

    return decorator


@retry_with_backoff()
def fetch_json(url: str) -> dict:
    """Fetch JSON, retrying timeouts and transient HTTP responses with backoff."""
    response = requests.get(url, timeout=5)
    response.raise_for_status()
    return response.json()
