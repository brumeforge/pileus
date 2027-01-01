import os
import sqlite3
import stat
import sys
from collections.abc import Iterator
from pathlib import Path
from unittest.mock import patch

import pytest
from django.core.management import call_command
from django.db import OperationalError, connection
from django.db.migrations.recorder import MigrationRecorder
from django.test import Client
from pytest_django.live_server_helper import LiveServer

from pileus import cli, config, server
from pileus.access.models import SigningKey
from pileus.accounts.models import User

HOST = "auth.example.com"


@pytest.mark.django_db
def test_the_portal_is_healthy_when_the_database_answers() -> None:
    assert Client(headers={"Host": HOST}).get("/healthz").status_code == 200


def test_the_portal_is_unhealthy_without_its_database() -> None:
    with patch.object(User.objects, "exists", side_effect=OperationalError("secret detail")):
        response = Client(headers={"Host": HOST}).get("/healthz")
    assert response.status_code == 503
    assert b"secret detail" not in response.content


def test_the_health_check_asks_the_running_portal(live_server: LiveServer) -> None:
    port = int(live_server.url.rsplit(":", 1)[1])
    assert server.is_healthy(config.load(), port)
    with patch.object(User.objects, "exists", side_effect=OperationalError):
        assert not server.is_healthy(config.load(), port)


def test_a_stopped_portal_is_unhealthy(monkeypatch: pytest.MonkeyPatch) -> None:
    assert not server.is_healthy(config.load(), port=1)
    monkeypatch.setattr(sys, "argv", ["pileus", "healthcheck"])
    with patch.object(server, "is_healthy", return_value=False), pytest.raises(SystemExit) as stop:
        cli.main()
    assert stop.value.code == 1


TABLE = "django_session"


def has_table(database: Path) -> bool:
    copy = sqlite3.connect(database)
    try:
        query = "SELECT count(*) FROM sqlite_master WHERE name = ?"
        return bool(copy.execute(query, [TABLE]).fetchone()[0])
    finally:
        copy.close()


@pytest.fixture
def old_database(transactional_db: None) -> Iterator[None]:
    call_command("migrate", "sessions", "zero", verbosity=0)
    yield
    call_command("migrate", verbosity=0)


@pytest.mark.usefixtures("old_database")
def test_the_database_is_copied_then_upgraded_before_serving(tmp_path: Path) -> None:
    loaded = config.load({**os.environ, "PILEUS_DATA_DIR": str(tmp_path)})
    with patch.object(os, "execv") as execv:
        server.serve(loaded)
    execv.assert_called_once()
    [copy] = (tmp_path / "backups").iterdir()
    assert copy.name.startswith("before-upgrade-")
    assert stat.S_IMODE(copy.stat().st_mode) == 0o600
    assert not has_table(copy)
    assert TABLE in connection.introspection.table_names()
    assert SigningKey.objects.count() == 1


@pytest.mark.usefixtures("old_database")
def test_the_first_copy_survives_an_upgrade_that_keeps_failing(tmp_path: Path) -> None:
    failure = patch.object(server, "call_command", side_effect=OperationalError)
    with failure, pytest.raises(SystemExit):
        server.upgrade_database(tmp_path)
    # Part of the upgrade went through before the restart.
    User.objects.create_user("later")
    with failure, pytest.raises(SystemExit):
        server.upgrade_database(tmp_path)
    [copy] = (tmp_path / "backups").iterdir()
    kept = sqlite3.connect(copy)
    assert kept.execute("SELECT count(*) FROM accounts_user").fetchone() == (0,)
    kept.close()

    server.upgrade_database(tmp_path)
    assert [path.name[:15] for path in copy.parent.iterdir()] == ["before-upgrade-"]


@pytest.mark.usefixtures("old_database")
def test_an_incomplete_copy_does_not_look_like_a_good_one(tmp_path: Path) -> None:
    (tmp_path / "backups").mkdir()
    (tmp_path / "backups" / "upgrade-in-progress.partial").write_text("interrupted")
    server.upgrade_database(tmp_path)
    [copy] = (tmp_path / "backups").iterdir()
    assert not has_table(copy)


@pytest.mark.django_db
def test_nothing_is_copied_without_an_upgrade(tmp_path: Path) -> None:
    server.upgrade_database(tmp_path)
    assert list(tmp_path.iterdir()) == []


@pytest.mark.django_db
@pytest.mark.parametrize("app", ["accounts", "account"])
def test_an_older_version_refuses_a_newer_database(tmp_path: Path, app: str) -> None:
    MigrationRecorder(connection).record_applied(app, "9999_from_the_future")
    with pytest.raises(SystemExit):
        server.upgrade_database(tmp_path)
