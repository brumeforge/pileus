import sys
from pathlib import Path

import pytest

from pileus import cli, config

SECRET = "s3cret-" * 6
MINIMAL = {
    "PILEUS_URL": "https://auth.example.com",
    "PILEUS_SECRET_KEY": SECRET,
    "PILEUS_SMTP_URL": "smtps://pileus%40example.com@mail.example.com",
    "PILEUS_SMTP_PASSWORD": "smtp-password",
}


def problems(**changes: str) -> str:
    with pytest.raises(config.ConfigError) as error:
        config.load(MINIMAL | changes)
    return str(error.value)


def test_the_address_the_key_and_the_mail_server_are_enough() -> None:
    loaded = config.load(MINIMAL)
    assert loaded.url == "https://auth.example.com"
    assert loaded.secret_key == SECRET
    assert loaded.smtp_url == config.SmtpServer("mail.example.com", 465, "pileus@example.com", True)
    assert loaded.mail_from == "pileus@example.com"
    assert loaded.data_dir == Path("data")


def test_every_missing_setting_is_reported_at_once() -> None:
    with pytest.raises(config.ConfigError) as error:
        config.load({})
    for name in ("PILEUS_URL", "PILEUS_SECRET_KEY", "PILEUS_SMTP_URL"):
        assert f"{name} is required" in str(error.value)


EVERY = MINIMAL | {"PILEUS_MAIL_FROM": "auth@example.com", "PILEUS_DATA_DIR": "elsewhere"}


@pytest.mark.parametrize("name", EVERY)
def test_every_setting_can_come_from_a_file(name: str, tmp_path: Path) -> None:
    file = tmp_path / "secret"
    file.write_text(EVERY[name] + "\n")
    environ = {k: v for k, v in EVERY.items() if k != name} | {f"{name}_FILE": str(file)}
    assert config.load(environ) == config.load(EVERY)


def test_a_setting_and_its_file_cannot_both_be_set() -> None:
    assert "are both set" in problems(PILEUS_SECRET_KEY_FILE="/run/secrets/key")


def test_an_empty_variable_counts_as_absent() -> None:
    assert config.load(MINIMAL | {"PILEUS_DATA_DIR": ""}).data_dir == Path("data")
    assert config.load(MINIMAL | {"PILEUS_SECRET_KEY_FILE": ""}).secret_key == SECRET
    assert "PILEUS_URL is required" in problems(PILEUS_URL=" ")


def test_an_empty_file_is_reported(tmp_path: Path) -> None:
    empty = tmp_path / "empty"
    empty.write_text("\n")
    assert "is empty" in problems(PILEUS_SECRET_KEY="", PILEUS_SECRET_KEY_FILE=str(empty))


@pytest.mark.parametrize("value", ["hunter2-hunter2", "nul\0byte", "x" * 5000])
def test_a_secret_set_as_a_file_path_is_not_shown(value: str) -> None:
    message = problems(PILEUS_SMTP_PASSWORD="", PILEUS_SMTP_PASSWORD_FILE=value)
    assert "PILEUS_SMTP_PASSWORD cannot be read" in message
    assert value not in message


@pytest.mark.parametrize(
    ("url", "reason"),
    [
        ("http://auth.example.com", "must start with https://"),
        ("http://localhost.example.com", "must start with https://"),
        ("https://auth.example.com/portal", "a scheme and a host only"),
        ("https://auth.example.com?a=b", "a scheme and a host only"),
        ("https://user@auth.example.com", "a scheme and a host only"),
        ("https://auth.example.com:port", "is not a valid address"),
        ("auth.example.com", "must name a host"),
        ("https://", "must name a host"),
        ("https://*", "must name a host"),
        ("https://.example.com", "must name a host"),
        ("https://auth.example.com.", "must name a host"),
        ("https://auth.ex ample.com", "must name a host"),
        ("https://é.example.com", "must name a host"),
        ("https://[::1]", "must name a host"),
    ],
)
def test_an_unsafe_or_wrong_address_is_refused(url: str, reason: str) -> None:
    message = problems(PILEUS_URL=url)
    assert "PILEUS_URL" in message
    assert reason in message


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        ("https://Auth.example.com/", "https://auth.example.com"),
        (" https://auth.example.com ", "https://auth.example.com"),
        ("https://auth.example.com:443", "https://auth.example.com"),
        ("https://auth.example.com:", "https://auth.example.com"),
        ("https://auth.example.com:8443", "https://auth.example.com:8443"),
        ("http://localhost:8000", "http://localhost:8000"),
    ],
)
def test_an_address_is_reduced_to_its_origin(url: str, expected: str) -> None:
    assert config.load(MINIMAL | {"PILEUS_URL": url}).url == expected


def test_a_short_key_is_refused() -> None:
    assert "PILEUS_SECRET_KEY must be at least 32" in problems(PILEUS_SECRET_KEY="k" * 31)
    assert config.load(MINIMAL | {"PILEUS_SECRET_KEY": "k" * 32}).secret_key == "k" * 32


@pytest.mark.parametrize(
    ("url", "port", "implicit_tls"),
    [
        ("smtps://a%40b.example@mail.example.com", 465, True),
        ("smtp://a%40b.example@mail.example.com", 587, False),
        ("smtps://a%40b.example@mail.example.com:2465", 2465, True),
        ("smtp://a%40b.example@mail_server", 587, False),
    ],
)
def test_the_scheme_chooses_the_encryption(url: str, port: int, implicit_tls: bool) -> None:
    smtp = config.load(MINIMAL | {"PILEUS_SMTP_URL": url}).smtp_url
    assert (smtp.port, smtp.implicit_tls) == (port, implicit_tls)


@pytest.mark.parametrize(
    ("url", "reason"),
    [
        ("https://mail.example.com", "must start with smtps://"),
        ("smtps://", "must name a host"),
        ("smtps://a:hidden-password@mail.example.com", "must not contain the password"),
    ],
)
def test_a_wrong_mail_server_is_refused(url: str, reason: str) -> None:
    message = problems(PILEUS_SMTP_URL=url)
    assert f"PILEUS_SMTP_URL {reason}" in message
    assert "hidden-password" not in message


def test_a_mail_account_and_its_password_go_together() -> None:
    assert "must name the account" in problems(PILEUS_SMTP_PASSWORD="")
    assert "must name the account" in problems(PILEUS_SMTP_URL="smtps://mail.example.com")


def test_a_mail_server_can_do_without_sign_in() -> None:
    relay = {"PILEUS_SMTP_URL": "smtp://mail.example.com", "PILEUS_SMTP_PASSWORD": ""}
    sender = {"PILEUS_MAIL_FROM": "auth@example.com"}
    assert config.load(MINIMAL | relay | sender).smtp_url.username == ""


def test_a_sender_is_needed_when_the_account_is_not_an_address() -> None:
    account = {"PILEUS_SMTP_URL": "smtps://apikey@mail.example.com"}
    assert "PILEUS_MAIL_FROM is required" in problems(**account)
    sender = "Portal <auth@example.com>"
    assert config.load(MINIMAL | account | {"PILEUS_MAIL_FROM": sender}).mail_from == sender


def test_an_unknown_setting_is_refused() -> None:
    assert "PILEUS_SMTP_PASWORD is not a known setting" in problems(PILEUS_SMTP_PASWORD="x")


def test_an_unreadable_accent_or_an_unknown_language_is_refused() -> None:
    assert "PILEUS_ACCENT is too light" in problems(PILEUS_ACCENT="#f59e0b")
    assert "PILEUS_DEFAULT_LANGUAGE must be one of: en, fr" in problems(
        PILEUS_DEFAULT_LANGUAGE="tlh"
    )


def test_a_time_zone_exists() -> None:
    for name in ("Europe/Pari", "../etc/passwd", "Europe"):
        assert "PILEUS_TIME_ZONE must be a time zone" in problems(PILEUS_TIME_ZONE=name)
    assert config.load(MINIMAL | {"PILEUS_TIME_ZONE": "Europe/Paris"}).time_zone == "Europe/Paris"


def test_sessions_last_a_whole_number_of_hours_or_days() -> None:
    loaded = config.load(MINIMAL)
    assert (loaded.session_hours, loaded.remember_days) == (12, 30)
    assert loaded.remember_by_default is True
    for value in ("0", "1001", "-1", "1.5", "a week"):
        assert "PILEUS_SESSION_HOURS must be a whole number" in problems(PILEUS_SESSION_HOURS=value)
    assert "PILEUS_REMEMBER_DAYS must be" in problems(PILEUS_REMEMBER_DAYS="0")
    assert config.load(MINIMAL | {"PILEUS_REMEMBER_DAYS": "7"}).remember_days == 7


def test_stay_signed_in_is_ticked_with_yes_or_no() -> None:
    assert config.load(MINIMAL | {"PILEUS_REMEMBER_BY_DEFAULT": "no"}).remember_by_default is False
    assert "PILEUS_REMEMBER_BY_DEFAULT must be yes or no" in problems(
        PILEUS_REMEMBER_BY_DEFAULT="false"
    )


def test_a_logo_is_a_small_image(tmp_path: Path) -> None:
    logo = tmp_path / "logo.svg"
    assert "PILEUS_LOGO cannot be read" in problems(PILEUS_LOGO=str(logo))
    logo.write_bytes(b"x" * 100_001)
    assert "PILEUS_LOGO must weigh at most" in problems(PILEUS_LOGO=str(logo))
    logo.write_bytes(b"x" * 100_000)
    assert config.load(MINIMAL | {"PILEUS_LOGO": str(logo)}).logo == logo
    page = logo.rename(tmp_path / "logo.html")
    assert "PILEUS_LOGO must be one of these files" in problems(PILEUS_LOGO=str(page))


@pytest.mark.parametrize("networks", ["0.0.0.0/0", "::/0", "nonsense", "172.18.0.1/16"])
def test_dangerous_proxies_are_refused(networks: str) -> None:
    assert "PILEUS_TRUSTED_PROXIES must" in problems(PILEUS_TRUSTED_PROXIES=networks)


def test_no_secret_is_shown() -> None:
    message = problems(PILEUS_URL="nowhere", PILEUS_SECRET_KEY="short-key")
    assert "short-key" not in message
    assert "smtp-password" not in message
    assert SECRET not in repr(config.load(MINIMAL))


def run(monkeypatch: pytest.MonkeyPatch, *arguments: str) -> None:
    monkeypatch.setattr(sys, "argv", ["pileus", *arguments])
    cli.main()


def test_the_configuration_can_be_checked_without_starting(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    monkeypatch.setenv("PILEUS_DATA_DIR", str(tmp_path / "data"))
    run(monkeypatch, "config", "check")
    assert "valid" in capsys.readouterr().out
    assert not (tmp_path / "data").exists()


def test_a_wrong_subcommand_shows_the_usage(monkeypatch: pytest.MonkeyPatch) -> None:
    with pytest.raises(SystemExit, match="Usage"):
        run(monkeypatch, "config", "chekc")


@pytest.mark.parametrize("arguments", [["config", "check"], ["migrate"]])
def test_a_wrong_configuration_stops_every_command(
    monkeypatch: pytest.MonkeyPatch, arguments: list[str]
) -> None:
    monkeypatch.setenv("PILEUS_URL", "http://auth.example.com")
    with pytest.raises(SystemExit, match="PILEUS_URL must start with https://"):
        run(monkeypatch, *arguments)


def test_the_data_directory_is_created_for_its_owner_only(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("PILEUS_DATA_DIR", str(tmp_path / "new" / "data"))
    run(monkeypatch, "version")
    run(monkeypatch, "version")
    assert (tmp_path / "new" / "data").stat().st_mode & 0o777 == 0o700


def test_a_data_directory_that_cannot_be_written_to_is_refused(tmp_path: Path) -> None:
    (tmp_path / "file").touch()
    (tmp_path / "read-only").mkdir(mode=0o500)
    for path in ("file", "file/data", "read-only", "read-only/data"):
        assert "PILEUS_DATA_DIR cannot be written to" in problems(
            PILEUS_DATA_DIR=str(tmp_path / path)
        )


def test_the_reference_page_is_up_to_date(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    run(monkeypatch, "config", "docs")
    page = Path(__file__).parent.parent / "docs" / "configuration.md"
    assert capsys.readouterr().out == page.read_text(), (
        "Run `uv run pileus config docs > docs/configuration.md`"
    )
