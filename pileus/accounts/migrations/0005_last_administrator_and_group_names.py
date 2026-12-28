from django.db import migrations

# Whatever rebuilds one of these tables must create its triggers again.
CREATE_TRIGGERS = """
CREATE TRIGGER an_administrator_stays_active
AFTER UPDATE OF is_active, is_superuser ON accounts_user
WHEN OLD.is_active AND OLD.is_superuser
    AND NOT EXISTS (SELECT 1 FROM accounts_user WHERE is_active AND is_superuser)
BEGIN SELECT RAISE(ABORT, 'the last active administrator must stay'); END;

CREATE TRIGGER an_administrator_is_left
AFTER DELETE ON accounts_user
WHEN OLD.is_active AND OLD.is_superuser
    AND NOT EXISTS (SELECT 1 FROM accounts_user WHERE is_active AND is_superuser)
BEGIN SELECT RAISE(ABORT, 'the last active administrator must stay'); END;

CREATE TRIGGER group_name_is_plain
BEFORE INSERT ON auth_group WHEN NEW.name = '' OR NEW.name GLOB '*[^a-z0-9-]*'
BEGIN SELECT RAISE(ABORT, 'a group name only has lowercase letters, digits and hyphens'); END;

CREATE TRIGGER group_name_stays_plain
BEFORE UPDATE OF name ON auth_group WHEN NEW.name = '' OR NEW.name GLOB '*[^a-z0-9-]*'
BEGIN SELECT RAISE(ABORT, 'a group name only has lowercase letters, digits and hyphens'); END;
"""
DROP_TRIGGERS = """
DROP TRIGGER an_administrator_stays_active;
DROP TRIGGER an_administrator_is_left;
DROP TRIGGER group_name_is_plain;
DROP TRIGGER group_name_stays_plain;
"""


class Migration(migrations.Migration):
    dependencies = [
        ("accounts", "0004_devices_signed_out"),
    ]

    operations = [
        migrations.AlterModelOptions(
            name="user", options={"verbose_name": "account", "verbose_name_plural": "accounts"}
        ),
        migrations.RunSQL(CREATE_TRIGGERS, DROP_TRIGGERS),
    ]
