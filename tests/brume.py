"""Checks every page that a test renders against the rules of Brume."""

import runpy
from collections.abc import Callable

from django.http import HttpRequest, HttpResponse

from pileus.settings import BASE_DIR

problems = runpy.run_path(str(BASE_DIR / "static/brume/check.py"))["problems"]


class BrumeMiddleware:
    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        response = self.get_response(request)
        is_page = response.headers.get("Content-Type", "").startswith("text/html")
        # The administration is still the one of Django.
        if is_page and response.content and not request.path.startswith("/administration/"):
            found = problems(response.text)
            assert not found, f"{request.path}: {found}"
        return response
