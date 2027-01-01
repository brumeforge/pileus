import logging
import re
import socket
import threading
from concurrent.futures import ThreadPoolExecutor
from smtplib import SMTPNotSupportedError
from typing import Any

import pytest
from django.core import mail as outbox
from django.core.mail.backends.smtp import EmailBackend
from django.utils import translation

from pileus import gunicorn_conf, mails
from pileus.accent import shades

MAIL = mails.Mail(
    subject="Subject",
    title="Title",
    greeting="Hello <b>Alice</b>,",
    paragraphs=["First & foremost.", "Second."],
    button="Open",
    link="https://auth.example.com/somewhere/",
    notes=["A note."],
)


def sent(language: str = "en") -> tuple[Any, str]:
    with translation.override(language):
        mails.send("alice@example.com", MAIL)
    message: Any = outbox.outbox[-1]
    return message, message.alternatives[0].content


def test_a_mail_says_the_same_as_text_and_as_html() -> None:
    message, html = sent()
    assert message.to == ["alice@example.com"]
    assert message.extra_headers["Auto-Submitted"] == "auto-generated"
    for text in ("First & foremost.", "Second.", "Open:", MAIL.link, "A note."):
        assert text in message.body
    for text in ("First &amp; foremost.", "Second.", ">Open</a>", MAIL.link, "A note."):
        assert text in html
    assert "Hello <b>Alice</b>," in message.body
    assert "Hello &lt;b&gt;Alice&lt;/b&gt;," in html


def test_a_mail_looks_like_the_portal(settings: Any) -> None:
    settings.PORTAL_NAME = "Home & garden"
    settings.PORTAL_ACCENT = "#0d7a5f"
    message, html = sent()
    assert "Sent by Home & garden, auth.example.com" in message.body
    assert "Sent by Home &amp; garden, auth.example.com" in html
    colours = shades("#0d7a5f")
    for shade in (*colours["accent"], *colours["link"]):
        assert shade in html


def test_bands_of_colour_take_the_place_of_the_mist(settings: Any) -> None:
    """Those of the mails of Brume, for the same accent."""
    settings.PORTAL_ACCENT = "#cb492c"
    _, html = sent()
    light = re.findall(r'class="on-mist-\d" style="background:(#\w+)', html)
    dark = re.findall(r"\.on-mist-\d\{background:(#\w+)", html)
    assert light == ["#db806b", "#eab6ab", "#f7e4df"]
    assert dark == ["#933927", "#5b2a22", "#2d1d1e"]


def test_a_mail_loads_nothing() -> None:
    _, html = sent()
    assert not re.search(r"<img|<link|<script|url\(|@import|src=", html)
    assert set(re.findall(r"https?://[^\"<\s]+", html)) == {MAIL.link}


def test_the_layout_is_translated() -> None:
    message, html = sent("fr")
    assert "Envoyé par Pileus" in message.body
    assert '<html lang="fr">' in html
    assert "Le bouton ne marche pas" in html


def test_a_failure_is_logged_and_does_not_stop_the_next_mails(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    done = threading.Event()

    def fail() -> None:
        raise ConnectionRefusedError("no mail server")

    with ThreadPoolExecutor(max_workers=1) as worker:
        monkeypatch.setattr(mails, "_worker", worker)
        mails.in_background(fail)
        mails.in_background(done.set)
        assert done.wait(5)
    [record] = caplog.records
    assert (record.levelno, record.message) == (logging.ERROR, "A mail could not be sent")
    assert "no mail server" in caplog.text


def test_the_page_does_not_wait_for_the_mail_server(monkeypatch: pytest.MonkeyPatch) -> None:
    server_answers = threading.Event()
    answered: list[bool] = []
    with ThreadPoolExecutor(max_workers=1) as worker:
        monkeypatch.setattr(mails, "_worker", worker)
        mails.in_background(lambda: answered.append(server_answers.wait(5)))
        server_answers.set()
    assert answered == [True]


def test_waiting_mails_leave_before_the_server_stops(monkeypatch: pytest.MonkeyPatch) -> None:
    sent: list[int] = []
    with ThreadPoolExecutor(max_workers=1) as worker:
        monkeypatch.setattr(mails, "_worker", worker)
        for number in range(3):
            mails.in_background(sent.append, number)
        gunicorn_conf.worker_exit(None, None)
        assert sent == [0, 1, 2]


def test_a_slow_mail_server_does_not_hold_the_server(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    server_answers = threading.Event()
    sent: list[int] = []
    with ThreadPoolExecutor(max_workers=1) as worker:
        monkeypatch.setattr(mails, "_worker", worker)
        mails.in_background(server_answers.wait, 5)
        mails.in_background(sent.append, 1)
        mails.finish(seconds=0.01)
        server_answers.set()
    assert sent == []
    assert "stopped before it could send every mail" in caplog.text


def test_nothing_is_sent_without_encryption() -> None:
    """To a server that does not offer STARTTLS, as an attacker on the way would pretend."""
    received: list[bytes] = []

    def serve(listener: socket.socket) -> None:
        connection, _ = listener.accept()
        with connection:
            connection.sendall(b"220 ready\r\n")
            while line := connection.recv(1024):
                received.append(line)
                connection.sendall(b"250 fine\r\n")

    with socket.create_server(("127.0.0.1", 0)) as listener:
        server = threading.Thread(target=serve, args=(listener,))
        server.start()
        backend = EmailBackend(
            alias="default",
            host="127.0.0.1",
            port=listener.getsockname()[1],
            username="alice",
            password="secret",
            use_tls=True,
            timeout=5,
        )
        with pytest.raises(SMTPNotSupportedError):
            backend.open()
        backend.close()
        server.join(5)
    assert all(line.lower().startswith((b"ehlo", b"quit")) for line in received)
