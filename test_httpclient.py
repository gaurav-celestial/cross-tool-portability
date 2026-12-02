import logging

import pytest
import requests
from pytest import MonkeyPatch

import httpclient
from httpclient import fetch_json


def _disable_waits(monkeypatch: MonkeyPatch, delays: list[float]) -> None:
    monkeypatch.setattr(httpclient.time, "sleep", delays.append)
    monkeypatch.setattr(httpclient.random, "uniform", lambda _low, high: high)


def test_fetch_json_success_on_first_try(requests_mock, monkeypatch):
    delays = []
    _disable_waits(monkeypatch, delays)
    requests_mock.get("https://example.com/data", json={"ok": True})

    result = fetch_json("https://example.com/data")

    assert result == {"ok": True}
    assert requests_mock.call_count == 1
    assert delays == []


def test_fetch_json_succeeds_after_retries(requests_mock, monkeypatch, caplog):
    delays = []
    _disable_waits(monkeypatch, delays)
    requests_mock.get(
        "https://example.com/data",
        [
            {"exc": requests.Timeout("simulated timeout")},
            {"status_code": 503},
            {"json": {"ok": True}},
        ],
    )

    with caplog.at_level(logging.WARNING, logger="httpclient"):
        result = fetch_json("https://example.com/data")

    assert result == {"ok": True}
    assert requests_mock.call_count == 3
    assert delays == [0.5, 1.0]
    assert "attempt 1/3" in caplog.text
    assert "attempt 2/3" in caplog.text
    assert "simulated timeout" in caplog.text


def test_fetch_json_raises_after_max_attempts(requests_mock, monkeypatch, caplog):
    delays = []
    _disable_waits(monkeypatch, delays)
    requests_mock.get("https://example.com/data", status_code=503)

    with caplog.at_level(logging.WARNING, logger="httpclient"):
        with pytest.raises(requests.HTTPError):
            fetch_json("https://example.com/data")

    assert requests_mock.call_count == 3
    assert delays == [0.5, 1.0]
    assert "failed on attempt 3/3" in caplog.text


def test_fetch_json_does_not_retry_other_client_errors(
    requests_mock, monkeypatch, caplog
):
    delays = []
    _disable_waits(monkeypatch, delays)
    requests_mock.get("https://example.com/data", status_code=404)

    with caplog.at_level(logging.ERROR, logger="httpclient"):
        with pytest.raises(requests.HTTPError):
            fetch_json("https://example.com/data")

    assert requests_mock.call_count == 1
    assert delays == []
    assert "failed on attempt 1/3" in caplog.text
