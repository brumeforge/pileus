from importlib import import_module

from django.db import migrations

USERNAMES = import_module("pileus.accounts.migrations.0001_initial").CREATE_TRIGGERS
ADMINISTRATORS_AND_GROUPS = import_module(
    "pileus.accounts.migrations.0005_last_administrator_and_group_names"
).CREATE_TRIGGERS


class Migration(migrations.Migration):
    dependencies = [
        ("accounts", "0006_invitations"),
    ]

    operations = [
        # Going back adds the field, which rebuilds the table and drops its triggers. Those of the
        # groups, on another table, are still there.
        migrations.RunSQL(
            migrations.RunSQL.noop,
            "DROP TRIGGER group_name_is_plain; DROP TRIGGER group_name_stays_plain;"
            + USERNAMES
            + ADMINISTRATORS_AND_GROUPS,
        ),
        migrations.RemoveField(model_name="user", name="theme"),
    ]
