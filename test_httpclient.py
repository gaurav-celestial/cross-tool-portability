from unittest.mock import patch

import requests

from httpclient import fetch_json, retry_with_backoff


def test_fetch_json_success(requests_mock):
    requests_mock.get("https://example.com/data", json={"ok": True})
    result = fetch_json("https://example.com/data")
    assert result == {"ok": True}


def test_fetch_json_raises_on_error(requests_mock):
    requests_mock.get("https://example.com/data", status_code=400)
    try:
        fetch_json("https://example.com/data")
        assert False, "expected an exception"
    except Exception:
        pass


def test_retry_succeeds_on_first_try():
    function = retry_with_backoff()(lambda: {"ok": True})

    assert function() == {"ok": True}


def test_retry_succeeds_after_retries():
    attempts = 0

    @retry_with_backoff(max_attempts=3, base_delay=0)
    def function():
        nonlocal attempts
        attempts += 1
        if attempts < 3:
            raise requests.exceptions.Timeout("timed out")
        return {"ok": True}

    with patch("httpclient.time.sleep") as sleep:
        assert function() == {"ok": True}

    assert attempts == 3
    assert sleep.call_count == 2


def test_retry_exhaustion_raises_after_max_attempts():
    attempts = 0

    @retry_with_backoff(max_attempts=3, base_delay=0)
    def function():
        nonlocal attempts
        attempts += 1
        raise requests.exceptions.Timeout("timed out")

    with patch("httpclient.time.sleep"):
        try:
            function()
            assert False, "expected a timeout"
        except requests.exceptions.Timeout:
            pass

    assert attempts == 3


def test_retry_does_not_retry_non_retryable_error():
    attempts = 0

    @retry_with_backoff(max_attempts=3, base_delay=0)
    def function():
        nonlocal attempts
        attempts += 1
        response = requests.Response()
        response.status_code = 404
        raise requests.exceptions.HTTPError(response=response)

    with patch("httpclient.time.sleep") as sleep:
        try:
            function()
            assert False, "expected an HTTP error"
        except requests.exceptions.HTTPError:
            pass

    assert attempts == 1
    sleep.assert_not_called()
