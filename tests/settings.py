import os

os.environ["PILEUS_SECRET_KEY"] = "test-secret-key-that-protects-nothing-at-all-0000"

from pileus.settings import *  # noqa: F403
