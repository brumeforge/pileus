import os
import sys

from django.core.management import execute_from_command_line

from pileus import config


def main() -> None:
    match sys.argv[1:]:
        case ["config", "docs"]:
            print(config.reference(), end="")
        case ["config", "check"]:
            _check_config()
            print("The configuration is valid.")
        case ["config", *_]:
            sys.exit("Usage: pileus config check|docs")
        case _:
            _check_config().data_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
            os.environ.setdefault("DJANGO_SETTINGS_MODULE", "pileus.settings")
            execute_from_command_line()


def _check_config() -> config.Config:
    try:
        return config.load()
    except config.ConfigError as error:
        sys.exit(str(error))
