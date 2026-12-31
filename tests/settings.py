import os
import tempfile
from pathlib import Path

# Whatever the developer exported must not change the tests.
for name in [name for name in os.environ if name.startswith("PILEUS_")]:
    del os.environ[name]

os.environ |= {
    "PILEUS_URL": "https://auth.example.com",
    "PILEUS_SECRET_KEY": "test-secret-key-that-protects-nothing-at-all",
    "PILEUS_SMTP_URL": "smtps://pileus%40example.com@mail.example.com",
    "PILEUS_SMTP_PASSWORD": "test",
}

from pileus.settings import *  # noqa: E402, F403

# Served from the sources: collecting them is only for the image.
STORAGES = {"staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"}}
WHITENOISE_USE_FINDERS = True
STATIC_ROOT = None  # type: ignore[assignment]

# In a file: Django never closes the connections of the test server to a database in memory.
DATABASES["default"]["TEST"] = {"NAME": Path(tempfile.mkdtemp()) / "test.sqlite3"}  # noqa: F405

MIDDLEWARE = ["tests.brume.BrumeMiddleware", *MIDDLEWARE]  # noqa: F405
