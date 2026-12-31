"""The accent colour: one setting gives the shades that Brume needs, readable in each theme.

They are close to those that Brume chose by hand for its own logos.
"""

import re
from dataclasses import dataclass

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
# The grounds of Brume that are the hardest to read on.
LIGHT_GROUND = (0xF3, 0xF5, 0xF7)
DARK_GROUND = (0x17, 0x1C, 0x25)

# WCAG AA for text. In white on the accent, in both themes, then for links.
WHITE_TEXT = 4.5
LINK = 5.5
# WCAG AA for the shape of a button is 3. White text would not be readable beyond 4.
DARK_BUTTON = 3.7

type Rgb = tuple[int, int, int]


@dataclass(frozen=True)
class Accent:
    light: str
    dark: str
    link_light: str
    link_dark: str
    selection_light: str
    selection_dark: str


def parse_accent(value: str) -> Accent:
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", value):
        raise ValueError("must be a colour written like #cb492c")
    colour = (int(value[1:3], 16), int(value[3:5], 16), int(value[5:7], 16))
    readable = _shade(colour, BLACK, [WHITE], WHITE_TEXT)
    if readable != colour:
        raise ValueError(f"is too light for the white text of buttons; {_hex(readable)} would do")
    selection_light, selection_dark = _mix(colour, WHITE, 0.82), _mix(colour, BLACK, 0.68)
    return Accent(
        light=_hex(colour),
        dark=_hex(_shade(colour, WHITE, [DARK_GROUND], DARK_BUTTON)),
        link_light=_hex(_shade(colour, BLACK, [LIGHT_GROUND, selection_light], LINK)),
        link_dark=_hex(_shade(colour, WHITE, [DARK_GROUND, selection_dark], LINK)),
        selection_light=_hex(selection_light),
        selection_dark=_hex(selection_dark),
    )


def _shade(colour: Rgb, towards: Rgb, grounds: list[Rgb], minimum: float) -> Rgb:
    """The closest shade that has the contrast on every ground, the colour itself if it does."""
    shades = (_mix(colour, towards, step / 100) for step in range(101))
    return next(
        shade for shade in shades if all(contrast(shade, ground) >= minimum for ground in grounds)
    )


def _mix(a: Rgb, b: Rgb, share: float) -> Rgb:
    red, green, blue = (round(x + (y - x) * share) for x, y in zip(a, b, strict=True))
    return red, green, blue


def contrast(a: Rgb, b: Rgb) -> float:
    """https://www.w3.org/TR/WCAG22/#dfn-contrast-ratio"""
    darker, lighter = sorted((_luminance(a), _luminance(b)))
    return (lighter + 0.05) / (darker + 0.05)


def _luminance(colour: Rgb) -> float:
    red, green, blue = (
        c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
        for c in (channel / 255 for channel in colour)
    )
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def _hex(colour: Rgb) -> str:
    return "#{:02x}{:02x}{:02x}".format(*colour)
