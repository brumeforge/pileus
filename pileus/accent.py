"""The accent colour: one setting gives a readable shade for each theme."""

import re
from dataclasses import dataclass

LIGHT_PAGE = (0xF4, 0xF5, 0xF7)
DARK_SURFACE = (0x20, 0x24, 0x2C)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

# WCAG AA for text. White text on the accent has a little more, as the page is not quite white.
LIGHT_CONTRAST = 4.5
DARK_CONTRAST = 6

type Rgb = tuple[int, int, int]


@dataclass(frozen=True)
class Accent:
    light: str
    dark: str


def parse_accent(value: str) -> Accent:
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", value):
        raise ValueError("must be a colour written like #2f62c4")
    colour = (int(value[1:3], 16), int(value[3:5], 16), int(value[5:7], 16))
    readable = _shade(colour, BLACK, LIGHT_PAGE, LIGHT_CONTRAST)
    if readable != colour:
        raise ValueError(f"is too light to be read on the page; {_hex(readable)} would do")
    return Accent(_hex(colour), _hex(_shade(colour, WHITE, DARK_SURFACE, DARK_CONTRAST)))


def _shade(colour: Rgb, towards: Rgb, background: Rgb, minimum: float) -> Rgb:
    """The closest shade that has the contrast, the colour itself if it does."""
    shades = (_mix(colour, towards, step / 100) for step in range(101))
    return next(shade for shade in shades if contrast(shade, background) >= minimum)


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
