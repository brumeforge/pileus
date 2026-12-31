from wsgiref.util import setup_testing_defaults

import pytest

from pileus.wsgi import application


# A request checks the connection again after a database error, such as one of an earlier test.
@pytest.mark.django_db
def test_visitors_come_by_https_whatever_the_proxy_says() -> None:
    environ: dict[str, object] = {"PATH_INFO": "/accent.css", "HTTP_HOST": "auth.example.com"}
    setup_testing_defaults(environ)
    received: dict[str, str] = {}

    def start_response(status: str, headers: list[tuple[str, str]]) -> None:
        received.update(headers, status=status)

    body = application(environ, start_response)
    getattr(body, "close", lambda: None)()
    assert received["status"] == "200 OK"
    assert "max-age=31536000" in received["Strict-Transport-Security"]
