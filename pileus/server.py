import logging
import os
import sqlite3
import sys
from datetime import UTC, datetime
from http.client import HTTPConnection, HTTPException
from pathlib import Path
from urllib.parse import urlsplit

import django
from django.apps import apps
from django.core.management import call_command
from django.db import connection
from django.db.migrations.executor import MigrationExecutor

from pileus.config import Config

logger = logging.getLogger(__name__)

PORT = 8000


def serve(config: Config) -> None:
    """Upgrade the database, then hand the process over to the web server."""
    django.setup()
    upgrade_database(config.data_dir)
    # Not before: its models need Django to be ready.
    from pileus.access.signing_keys import ensure_signing_key

    ensure_signing_key()
    gunicorn = Path(sys.executable).with_name("gunicorn")
    os.execv(  # noqa: S606
        gunicorn, ["gunicorn", "--config=python:pileus.gunicorn_conf", "pileus.wsgi"]
    )


def upgrade_database(data_dir: Path) -> None:
    """Migrate, keeping a copy of the database as it was before.

    The copy only gets its final name once the upgrade has succeeded. If it fails and the container
    restarts, the first copy is kept: a new one would hold a half-upgraded database.
    """
    executor = MigrationExecutor(connection)
    applied = set(executor.loader.applied_migrations)
    known = executor.loader.disk_migrations
    replaced = {key for migration in known.values() for key in migration.replaces}
    installed = {app.label for app in apps.get_app_configs()}
    if any(app in installed for app, _ in applied - set(known) - replaced):
        logger.critical(
            "A newer version of Pileus has upgraded this database. Use that version again, or "
            "restore the copy made before the upgrade."
        )
        sys.exit(1)

    backups = data_dir / "backups"
    pending = backups / "upgrade-in-progress.sqlite3"
    if applied and executor.migration_plan(executor.loader.graph.leaf_nodes()):
        backups.mkdir(mode=0o700, exist_ok=True)
        if not pending.exists():
            _copy_database(pending)
        logger.info("Upgrading the database. The previous one is in %s.", pending)

    try:
        call_command("migrate", interactive=False, verbosity=0)
    except Exception:
        logger.critical("The database could not be upgraded.", exc_info=True)
        sys.exit(1)

    if pending.exists():
        final = backups / f"before-upgrade-{datetime.now(UTC):%Y%m%dT%H%M%SZ}.sqlite3"
        pending.rename(final)
        logger.info("The database is upgraded. The previous one is in %s.", final)


def _copy_database(path: Path) -> None:
    """Never leave an incomplete copy under a name that looks like a good one."""
    partial = path.with_suffix(".partial")
    partial.unlink(missing_ok=True)
    partial.touch(mode=0o600)
    copy = sqlite3.connect(partial)
    try:
        connection.ensure_connection()
        connection.connection.backup(copy)
    finally:
        copy.close()
    partial.rename(path)


def is_healthy(config: Config, port: int = PORT) -> bool:
    http = HTTPConnection("127.0.0.1", port, timeout=3)
    try:
        http.request("GET", "/healthz", headers={"Host": urlsplit(config.url).netloc})
        return http.getresponse().status == 200
    except OSError, HTTPException:
        return False
    finally:
        http.close()
