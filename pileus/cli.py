import os
import sys

from django.core.management import execute_from_command_line

from pileus import config, server


def main() -> None:
    match sys.argv[1:]:
        case ["config", "docs"]:
            print(config.reference(), end="")
        case ["config", "check"]:
            _check_config()
            print("The configuration is valid.")
        case ["config", *_]:
            sys.exit("Usage: pileus config check|docs")
        case ["healthcheck"]:
            sys.exit(0 if server.is_healthy(_check_config()) else 1)
        case ["serve"]:
            server.serve(_prepare())
        case _:
            _prepare()
            execute_from_command_line()


def _prepare() -> config.Config:
    loaded = _check_config()
    loaded.data_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "pileus.settings")
    return loaded


def _check_config() -> config.Config:
    try:
        return config.load()
    except config.ConfigError as error:
        sys.exit(str(error))
