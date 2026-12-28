import pytest
from django.core.management import call_command
from django.db import connection
from django.db.migrations.loader import MigrationLoader


def triggers() -> set[str]:
    with connection.cursor() as cursor:
        cursor.execute("SELECT name FROM sqlite_master WHERE type = 'trigger'")
        return {name for (name,) in cursor.fetchall()}


@pytest.mark.django_db(transaction=True)
def test_usernames_stay_protected_whatever_the_version() -> None:
    """Changing a table of SQLite often rebuilds it, which silently drops its triggers."""
    expected = triggers()
    assert expected
    names = sorted(
        name for app, name in MigrationLoader(connection).graph.nodes if app == "accounts"
    )
    try:
        for name in [*reversed(names), *names]:
            call_command("migrate", "accounts", name, verbosity=0)
            assert triggers() == expected, name
    finally:
        call_command("migrate", verbosity=0)
