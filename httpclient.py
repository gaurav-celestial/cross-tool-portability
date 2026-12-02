"""HTTP fetch helper that retries transient upstream failures."""

import logging
import random
import time
from collections.abc import Callable
from functools import wraps
from typing import ParamSpec, TypeVar

import requests

logger = logging.getLogger(__name__)

# These usually clear without a change to the request. Any other 4xx means
# the call itself is invalid and must fail on the first attempt.
_TRANSIENT_STATUS_CODES = frozenset({429, 502, 503, 504})

P = ParamSpec("P")
R = TypeVar("R")


def _is_transient(exc: BaseException) -> bool:
    """Return whether this failure is worth another attempt."""
    if isinstance(exc, requests.Timeout):
        return True
    if isinstance(exc, requests.HTTPError) and exc.response is not None:
        return exc.response.status_code in _TRANSIENT_STATUS_CODES
    return False


def _backoff_seconds(attempt: int, base_delay: float) -> float:
    """Spread retries so concurrent callers do not hit the upstream together.

    ``attempt`` is the 1-based number of the try that just failed. The sleep
    is drawn from the upper half of an exponential window
    (``base_delay * 2**(attempt-1)``) so the wait grows but is never aligned.
    """
    window = base_delay * (2 ** (attempt - 1))
    return random.uniform(window / 2, window)


def retry_with_backoff(
    max_attempts: int = 3,
    base_delay: float = 0.5,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Retry a call when the failure is likely to clear on its own.

    A fixed ``max_attempts`` cap keeps a stuck upstream from hanging the
    tool. Jittered exponential backoff (default base delay 0.5s) spaces the
    retries. Timeouts and HTTP 429/502/503/504 are retried; every other
    error, including 4xx responses other than 429, is raised immediately.
    """

    def decorator(fn: Callable[P, R]) -> Callable[P, R]:
        @wraps(fn)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            for attempt in range(1, max_attempts + 1):
                try:
                    return fn(*args, **kwargs)
                except Exception as exc:
                    if attempt >= max_attempts or not _is_transient(exc):
                        logger.error(
                            "request failed on attempt %s/%s: %s",
                            attempt,
                            max_attempts,
                            exc,
                        )
                        raise
                    delay = _backoff_seconds(attempt, base_delay)
                    logger.warning(
                        "retrying attempt %s/%s in %.3fs: %s",
                        attempt,
                        max_attempts,
                        delay,
                        exc,
                    )
                    time.sleep(delay)
            raise RuntimeError("retry loop exited without a result")

        return wrapper

    return decorator


@retry_with_backoff()
def fetch_json(url: str) -> dict:
    """GET ``url`` and return its JSON body.

    Transient failures (timeouts and HTTP 429/502/503/504) are retried with
    jittered exponential backoff, up to 3 attempts by default. Other client
    errors fail on the first attempt so a bad request is not repeated.
    """
    response = requests.get(url, timeout=5)
    response.raise_for_status()
    return response.json()
