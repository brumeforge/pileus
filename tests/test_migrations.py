import pytest
from django.core.management import call_command
from django.db import connection
from django.db.migrations.loader import MigrationLoader

from pileus.access.models import Application


def triggers() -> set[str]:
    with connection.cursor() as cursor:
        cursor.execute("SELECT name FROM sqlite_master WHERE type = 'trigger'")
        return {name for (name,) in cursor.fetchall()}


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("app", ["accounts", "access"])
def test_no_version_loses_a_protection(app: str) -> None:
    """Changing a table of SQLite often rebuilds it, which silently drops its triggers."""
    expected = triggers()
    assert {"username_is_final", "openid_client_keeps_one_flow"} <= expected
    nodes = MigrationLoader(connection).graph.nodes
    names = sorted(name for owner, name in nodes if owner == app)
    on_the_way_back = {}
    try:
        for name in reversed(names):
            call_command("migrate", app, name, verbosity=0)
            on_the_way_back[name] = triggers()
        kept: set[str] = set()
        for name in names:
            call_command("migrate", app, name, verbosity=0)
            assert triggers() == on_the_way_back[name], name
            assert kept <= triggers(), name
            kept = triggers()
        assert kept == expected
    finally:
        call_command("migrate", verbosity=0)


@pytest.mark.django_db(transaction=True)
def test_openid_connect_keeps_the_applications() -> None:
    """Of version 0.1.0, whose table is rebuilt to make the domain optional."""
    try:
        call_command("migrate", "access", "0003", verbosity=0)
        with connection.cursor() as cursor:
            cursor.execute("INSERT INTO auth_group (id, name) VALUES (1, 'family')")
            cursor.execute(
                "INSERT INTO access_application (id, name, domain, open_paths)"
                " VALUES (1, 'Films', 'films.example.com', '/status')"
            )
            cursor.execute(
                "INSERT INTO access_rule (application_id, group_id, level) VALUES (1, 1, 2)"
            )
        call_command("migrate", verbosity=0)
        films = Application.objects.get()
        assert (films.name, films.domain, films.open_paths) == (
            "Films",
            "films.example.com",
            "/status",
        )
        assert films.rules.get().level == 2
        assert not hasattr(films, "openid")
    finally:
        call_command("migrate", verbosity=0)
