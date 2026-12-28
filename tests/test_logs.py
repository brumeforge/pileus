import json
import logging
import sys

from django.test import RequestFactory
from django.urls import resolve

from pileus.logs import LOGGING, JsonFormatter


def test_an_entry_is_one_line_of_json() -> None:
    try:
        raise RuntimeError("broken")
    except RuntimeError:
        record = logging.LogRecord("a", logging.ERROR, "", 0, "x\ny %s", ("é",), sys.exc_info())
    line = JsonFormatter().format(record)
    assert "\n" not in line
    entry = json.loads(line)
    assert (entry["level"], entry["logger"], entry["message"]) == ("ERROR", "a", "x\ny é")
    assert "RuntimeError: broken" in entry["exception"]


def test_the_address_of_a_request_is_never_written() -> None:
    record = logging.LogRecord(
        "django.request", logging.ERROR, "", 0, "Error: %s", ("/reset/secret-token",), None
    )
    request = RequestFactory().get("/reset/secret-token?key=secret-token")
    record.__dict__ |= {"status_code": 500, "request": request}
    entry = json.loads(JsonFormatter().format(record))
    assert entry["message"] == "500 GET unknown page"
    request.resolver_match = resolve("/healthz")
    assert json.loads(JsonFormatter().format(record))["message"] == "500 GET healthz"


def test_gunicorn_does_not_write_it_either() -> None:
    message = "Error handling request %s %s"
    args = ("GET", "/reset/secret-token")
    record = logging.LogRecord("gunicorn.error", logging.ERROR, "", 0, message, args, None)
    assert "secret-token" not in JsonFormatter().format(record)


def test_errors_reach_the_output_outside_of_debugging() -> None:
    assert LOGGING["loggers"]["django"]["handlers"] == ["console"]  # type: ignore[index]
