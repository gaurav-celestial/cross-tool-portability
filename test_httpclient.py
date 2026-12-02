import requests

from httpclient import fetch_json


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


URL = "https://example.com/data"


def _no_sleep(monkeypatch):
    delays = []
    monkeypatch.setattr("httpclient.time.sleep", delays.append)
    return delays


def test_succeeds_first_try_without_retry(requests_mock, monkeypatch, caplog):
    delays = _no_sleep(monkeypatch)
    requests_mock.get(URL, json={"ok": True})
    assert fetch_json(URL) == {"ok": True}
    assert requests_mock.call_count == 1
    assert delays == []
    assert "retrying" not in caplog.text


def test_succeeds_after_retries_and_logs(requests_mock, monkeypatch, caplog):
    delays = _no_sleep(monkeypatch)
    requests_mock.get(
        URL,
        [
            {"status_code": 503},
            {"status_code": 429},
            {"json": {"ok": True}},
        ],
    )
    with caplog.at_level("WARNING"):
        assert fetch_json(URL) == {"ok": True}
    assert requests_mock.call_count == 3
    assert len(delays) == 2
    assert "attempt 1/3 failed (HTTP 503)" in caplog.text
    assert "attempt 2/3 failed (HTTP 429)" in caplog.text


def test_raises_after_max_attempts(requests_mock, monkeypatch):
    delays = _no_sleep(monkeypatch)
    requests_mock.get(URL, exc=requests.Timeout)
    try:
        fetch_json(URL)
        assert False, "expected a Timeout"
    except requests.Timeout:
        pass
    assert requests_mock.call_count == 3
    assert len(delays) == 2


def test_non_retryable_error_fails_fast(requests_mock, monkeypatch):
    delays = _no_sleep(monkeypatch)
    requests_mock.get(URL, status_code=404)
    try:
        fetch_json(URL)
        assert False, "expected an HTTPError"
    except requests.HTTPError:
        pass
    assert requests_mock.call_count == 1
    assert delays == []
