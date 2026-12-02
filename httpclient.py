import functools
import logging
import random
import time
from typing import Any, Callable, TypeVar

import requests

logger = logging.getLogger(__name__)

F = TypeVar("F", bound=Callable[..., Any])

RETRYABLE_STATUS_CODES = frozenset({429, 502, 503, 504})


def _retry_reason(exc: Exception) -> str | None:
    """Return a human-readable reason if exc is transient, else None.

    Kept separate so the transient/non-transient policy lives in one place:
    timeouts and 429/502/503/504 are retried; every other error (including
    other 4xx) must fail immediately.
    """
    if isinstance(exc, requests.Timeout):
        return "timeout"
    if isinstance(exc, requests.HTTPError) and exc.response is not None:
        if exc.response.status_code in RETRYABLE_STATUS_CODES:
            return f"HTTP {exc.response.status_code}"
    return None


def retry_with_backoff(
    max_attempts: int = 3, base_delay: float = 0.5
) -> Callable[[F], F]:
    """Retry the wrapped call on transient failures with exponential backoff.

    Why: a single timeout or 429/502/503/504 should not crash the tool, but
    retrying non-transient errors (other 4xx) would only waste time, so those
    fail immediately. The delay doubles each attempt (base_delay * 2**n) and
    uses full jitter (a random value between 0 and that cap) so many clients
    retrying at once do not hit the server in lockstep. max_attempts is the
    total number of tries, including the first. Every retry and the final
    failure are logged.
    """
    if max_attempts < 1:
        raise ValueError("max_attempts must be >= 1")

    def decorator(func: F) -> F:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as exc:
                    reason = _retry_reason(exc)
                    if reason is None:
                        logger.error(
                            "%s failed with non-retryable error: %s", func.__name__, exc
                        )
                        raise
                    if attempt == max_attempts:
                        logger.error(
                            "%s failed after %d attempts (%s): giving up",
                            func.__name__, max_attempts, reason,
                        )
                        raise
                    delay = random.uniform(0, base_delay * 2 ** (attempt - 1))
                    logger.warning(
                        "%s attempt %d/%d failed (%s); retrying in %.2fs",
                        func.__name__, attempt, max_attempts, reason, delay,
                    )
                    time.sleep(delay)
            raise AssertionError("unreachable")  # pragma: no cover

        return wrapper  # type: ignore[return-value]

    return decorator


@retry_with_backoff()
def fetch_json(url: str) -> dict:
    """Fetch JSON from url, retrying transient failures.

    Retries up to 3 attempts total (see retry_with_backoff) on timeouts and
    429/502/503/504 responses; other HTTP errors are raised immediately.
    """
    response = requests.get(url, timeout=5)
    response.raise_for_status()
    return response.json()
