"""The accent colour: one setting gives the shades that Brume needs, readable in each theme."""

import re
import runpy
from pathlib import Path
from typing import Any

# The tool that Brume comes with: a script in a folder of static files, not a module.
_brume: dict[str, Any] = runpy.run_path(
    str(Path(__file__).parent / "static/brume/accent.py"), run_name="brume_accent"
)

type Roles = dict[str, tuple[str, str]]


def parse_accent(value: str) -> str:
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", value):
        raise ValueError("must be a colour written like #cb492c")
    colour = value.lower()
    readable = shades(colour)["accent"][0]
    if readable != colour:
        raise ValueError(f"is too light for the white text of buttons; {readable} would do")
    return colour


def shades(colour: str) -> Roles:
    """For each role, the one of the light theme then of the dark one."""
    roles: Roles = _brume["roles"](colour)
    return roles


def style_sheet(colour: str) -> str:
    css: str = _brume["css"](colour)
    return css
