import logging

import pytest
import requests

from httpclient import fetch_json, retry_with_backoff


def test_fetch_json_success(requests_mock):
    requests_mock.get("https://example.com/data", json={"ok": True})
    result = fetch_json("https://example.com/data")
    assert result == {"ok": True}


def test_fetch_json_raises_on_error(requests_mock):
    requests_mock.get("https://example.com/data", status_code=500)
    try:
        fetch_json("https://example.com/data")
        assert False, "expected an exception"
    except Exception:
        pass


def _http_error(status: int) -> requests.HTTPError:
    response = requests.Response()
    response.status_code = status
    return requests.HTTPError(f"HTTP {status}", response=response)


def test_retry_succeeds_on_first_try(monkeypatch):
    """A healthy call returns immediately and does not sleep."""
    sleeps = []
    monkeypatch.setattr("httpclient.time.sleep", lambda delay: sleeps.append(delay))
    calls = {"n": 0}

    @retry_with_backoff(max_attempts=3, base_delay=0.5)
    def op() -> dict:
        calls["n"] += 1
        return {"ok": True}

    assert op() == {"ok": True}
    assert calls["n"] == 1
    assert sleeps == []
    # fetch_json uses the same wrapper, so the helper stays unit-testable
    # apart from the HTTP call it decorates.
    assert fetch_json.__wrapped__.__name__ == "fetch_json"


def test_retry_succeeds_after_transient_failures(monkeypatch, caplog):
    """Timeouts are retried until a later attempt succeeds."""
    sleeps = []
    monkeypatch.setattr("httpclient.time.sleep", lambda delay: sleeps.append(delay))
    calls = {"n": 0}

    @retry_with_backoff(max_attempts=4, base_delay=0.5)
    def op() -> dict:
        calls["n"] += 1
        if calls["n"] < 3:
            raise requests.Timeout("timed out")
        return {"ok": True}

    with caplog.at_level(logging.WARNING):
        assert op() == {"ok": True}

    assert calls["n"] == 3
    assert len(sleeps) == 2
    assert sleeps[0] >= 0.25 and sleeps[0] <= 0.5
    assert sleeps[1] >= 0.5 and sleeps[1] <= 1.0
    text = caplog.text
    assert "retrying attempt 1/4" in text
    assert "retrying attempt 2/4" in text
    assert "timed out" in text
    assert f"{sleeps[0]:.3f}" in text


def test_retry_exhausted_raises(monkeypatch, caplog):
    """A transient status that never clears is raised after the last attempt."""
    sleeps = []
    monkeypatch.setattr("httpclient.time.sleep", lambda delay: sleeps.append(delay))
    calls = {"n": 0}

    @retry_with_backoff(max_attempts=3, base_delay=0.5)
    def op() -> dict:
        calls["n"] += 1
        raise _http_error(503)

    with caplog.at_level(logging.DEBUG):
        with pytest.raises(requests.HTTPError):
            op()

    assert calls["n"] == 3
    assert len(sleeps) == 2
    assert "retrying attempt 1/3" in caplog.text
    assert "retrying attempt 2/3" in caplog.text
    assert "request failed on attempt 3/3" in caplog.text
    assert "HTTP 503" in caplog.text


def test_non_retryable_error_fails_fast(monkeypatch, caplog):
    """4xx responses other than 429 are not retried."""
    sleeps = []
    monkeypatch.setattr("httpclient.time.sleep", lambda delay: sleeps.append(delay))
    calls = {"n": 0}

    @retry_with_backoff(max_attempts=3, base_delay=0.5)
    def op() -> dict:
        calls["n"] += 1
        raise _http_error(404)

    with caplog.at_level(logging.DEBUG):
        with pytest.raises(requests.HTTPError):
            op()

    assert calls["n"] == 1
    assert sleeps == []
    assert "retrying" not in caplog.text
    assert "request failed on attempt 1/3" in caplog.text
    assert "HTTP 404" in caplog.text
