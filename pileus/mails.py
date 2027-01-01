"""Every mail of Pileus: one layout, as text and as HTML."""

import logging
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.db import close_old_connections
from django.template.loader import render_to_string

from pileus.accent import shades
from pileus.context import portal_host

logger = logging.getLogger(__name__)

_worker = ThreadPoolExecutor(max_workers=1, thread_name_prefix="mails")


@dataclass(frozen=True)
class Mail:
    subject: str
    title: str
    greeting: str
    paragraphs: list[str]
    button: str
    link: str
    notes: list[str] = field(default_factory=list)
    details: list[tuple[str, str]] = field(default_factory=list)


def in_background[**P](job: Callable[P, object], *args: P.args, **kwargs: P.kwargs) -> None:
    """The page neither waits for the mail server nor tells, by its duration, if a mail leaves."""
    _worker.submit(_run, lambda: job(*args, **kwargs))


def _run(job: Callable[[], object]) -> None:
    try:
        job()
    except Exception:
        # Nobody is waiting for the result: the logs are the only place to tell.
        logger.exception("A mail could not be sent")
    finally:
        close_old_connections()


def finish(seconds: float = 5) -> None:
    """Before the server stops: sends what waits, unless the mail server is too slow for that."""
    try:
        _worker.submit(lambda: None).result(seconds)
    except TimeoutError:
        logger.error("The portal stopped before it could send every mail")
    _worker.shutdown(wait=False, cancel_futures=True)


def _mist(sky: str) -> list[dict[str, object]]:
    """The bands where the sky of a mail fades into its page, as in the mails of Brume."""
    return [
        {
            "height": height,
            "light": _mix(sky, "#ffffff", share),
            "dark": _mix(sky, "#11151c", share),
        }
        for height, share in ((8, 0.3), (6, 0.6), (4, 0.85))
    ]


def _mix(start: str, end: str, share: float) -> str:
    pairs = zip(bytes.fromhex(start[1:]), bytes.fromhex(end[1:]), strict=True)
    return "#" + bytes(round(a * (1 - share) + b * share) for a, b in pairs).hex()


def send(address: str, mail: Mail) -> None:
    """In the active language."""
    colours = shades(settings.PORTAL_ACCENT)
    context = {
        "mail": mail,
        "portal_name": settings.PORTAL_NAME,
        "host": portal_host(),
        "colours": colours,
        "mist": _mist(colours["accent"][0]),
    }
    message = EmailMultiAlternatives(
        mail.subject,
        render_to_string("mails/mail.txt", context),
        to=[address],
        # No "out of office" in reply.
        headers={"Auto-Submitted": "auto-generated"},
    )
    message.attach_alternative(render_to_string("mails/mail.html", context), "text/html")
    message.send()
