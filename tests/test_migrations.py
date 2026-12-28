import pytest
from django.core.management import call_command
from django.db import connection
from django.db.migrations.loader import MigrationLoader


def triggers() -> set[str]:
    with connection.cursor() as cursor:
        cursor.execute("SELECT name FROM sqlite_master WHERE type = 'trigger'")
        return {name for (name,) in cursor.fetchall()}


@pytest.mark.django_db(transaction=True)
def test_no_version_loses_a_protection() -> None:
    """Changing a table of SQLite often rebuilds it, which silently drops its triggers."""
    expected = triggers()
    assert "username_is_final" in expected
    names = sorted(
        name for app, name in MigrationLoader(connection).graph.nodes if app == "accounts"
    )
    on_the_way_back = {}
    try:
        for name in reversed(names):
            call_command("migrate", "accounts", name, verbosity=0)
            on_the_way_back[name] = triggers()
        kept: set[str] = set()
        for name in names:
            call_command("migrate", "accounts", name, verbosity=0)
            assert triggers() == on_the_way_back[name], name
            assert kept <= triggers(), name
            kept = triggers()
        assert kept == expected
    finally:
        call_command("migrate", verbosity=0)
