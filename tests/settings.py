import os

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

# The live server of the tests needs it.
STATIC_URL = "static/"
