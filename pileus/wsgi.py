import os
from collections.abc import Iterable
from typing import Any
from urllib.parse import urlsplit

from django.conf import settings
from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "pileus.settings")

_django = get_wsgi_application()

SCHEME = urlsplit(settings.PORTAL_URL).scheme


def application(environ: dict[str, Any], start_response: Any) -> Iterable[bytes]:
    # The proxy ends TLS: the public address tells how visitors come in, better than a header.
    environ["wsgi.url_scheme"] = SCHEME
    return _django(environ, start_response)
