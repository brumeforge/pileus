from importlib import import_module

from django.db import migrations, models

CREATE_TRIGGERS = import_module("pileus.accounts.migrations.0001_initial").CREATE_TRIGGERS


class Migration(migrations.Migration):
    dependencies = [
        ("accounts", "0003_emails"),
    ]

    operations = [
        migrations.AddField(
            model_name="user",
            name="devices_signed_out",
            field=models.PositiveIntegerField(default=0, editable=False),
        ),
        # Adding a field rebuilds the table, which drops its triggers.
        migrations.RunSQL(CREATE_TRIGGERS, migrations.RunSQL.noop),
    ]
