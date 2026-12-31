"""Gives the colors that Brume needs from the one of a logo, readable in both themes. Needs Python 3, nothing to install.

    python3 static/brume/accent.py 0b6b4f > static/accent.css

From Python, `css("#0b6b4f")` returns the same text, and `roles("#0b6b4f")` the colors alone, for an email or an icon.
"""
import argparse
import math
import re
import sys

WHITE = "#ffffff"
# WCAG AA asks for 4.5. A link also has to be told from the text around it: the logos of Brume all have more.
TEXT = 4.5
LINK = 5.5


def roles(color):
    """The light and the dark shade of each role. A color too light for white text is darkened, just enough."""
    if not re.fullmatch(r"#?[0-9a-fA-F]{6}", color):
        raise ValueError(f"{color!r} is not a color written like #1668f5")
    color = "#" + color[-6:].lower()
    lightness, chroma, hue = to_oklch(color)
    accent = color if contrast(WHITE, color) >= TEXT else lightest(chroma, hue, lightness, WHITE, TEXT)
    # The lightness and the limits of chroma are those of the logos of Brume. At this lightness, the selection is darker
    # than the grounds of the light theme: a link that is readable on it is readable everywhere.
    selection = to_hex(0.925, min(0.28 * chroma, 0.04), hue)
    return {
        "accent": (accent, lightest(chroma, hue, 1, WHITE, TEXT)),
        "on-accent": (WHITE, WHITE),
        "link": (lightest(chroma, hue, to_oklch(accent)[0], selection, LINK), to_hex(0.74, min(chroma, 0.13), hue)),
        "selection": (selection, to_hex(0.29, min(0.54 * chroma, 0.087), hue)),
    }


def css(color):
    shades = {name: light if light == dark else f"light-dark({light}, {dark})" for name, (light, dark) in roles(color).items()}
    return ":root {\n" + "".join(f"  --{name}: {value};\n" for name, value in shades.items()) + "}\n"


def lightest(chroma, hue, lightness, ground, minimum):
    """The lightest shade, up to this lightness, that keeps the contrast on a light ground."""
    shade = to_hex(lightness, chroma, hue)
    if contrast(shade, ground) >= minimum:
        return shade
    return to_hex(largest(lightness, lambda value: contrast(to_hex(value, chroma, hue), ground) >= minimum), chroma, hue)


def largest(high, fits):
    low = 0
    for _ in range(16):
        middle = (low + high) / 2
        low, high = (middle, high) if fits(middle) else (low, middle)
    return low


def contrast(a, b):
    """https://www.w3.org/TR/WCAG22/#dfn-contrast-ratio"""
    low, high = sorted(0.2126 * red + 0.7152 * green + 0.0722 * blue for red, green, blue in (to_linear(a), to_linear(b)))
    return (high + 0.05) / (low + 0.05)


def to_linear(color):
    channels = (int(color[at : at + 2], 16) / 255 for at in (1, 3, 5))
    return [value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4 for value in channels]


# OKLCH: a shade keeps its hue when its lightness changes. https://bottosson.github.io/posts/oklab/
def to_oklch(color):
    red, green, blue = to_linear(color)
    l = (0.4122214708 * red + 0.5363325363 * green + 0.0514459929 * blue) ** (1 / 3)
    m = (0.2119034982 * red + 0.6806995451 * green + 0.1073969566 * blue) ** (1 / 3)
    s = (0.0883024619 * red + 0.2817188376 * green + 0.6299787005 * blue) ** (1 / 3)
    a = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s
    b = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s
    return 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s, math.hypot(a, b), math.atan2(b, a)


def to_hex(lightness, chroma, hue):
    """The color with this lightness and this hue, as vivid as a screen can show it."""
    if not on_screen(from_oklch(lightness, chroma, hue)):
        chroma = largest(chroma, lambda value: on_screen(from_oklch(lightness, value, hue)))
    linear = (min(max(value, 0), 1) for value in from_oklch(lightness, chroma, hue))
    channels = (value * 12.92 if value <= 0.0031308 else 1.055 * value ** (1 / 2.4) - 0.055 for value in linear)
    return "#" + "".join(f"{round(value * 255):02x}" for value in channels)


def on_screen(linear):
    return all(-0.0001 <= value <= 1.0001 for value in linear)


def from_oklch(lightness, chroma, hue):
    a, b = chroma * math.cos(hue), chroma * math.sin(hue)
    l = (lightness + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m = (lightness - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s = (lightness - 0.0894841775 * a - 1.2914855480 * b) ** 3
    return (
        4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
        -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
        -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s,
    )


def main():
    parser = argparse.ArgumentParser(description="Prints the colors that Brume needs, from the one of a logo.")
    parser.add_argument("color", help="six hexadecimal digits, such as 1668f5, with or without a #")
    color = parser.parse_args().color
    try:
        stylesheet, accent = css(color), roles(color)["accent"][0]
    except ValueError as error:
        parser.error(error)
    given = "#" + color[-6:].lower()
    if accent != given:
        print(f"{given} is too light for white text: the main color is {accent}", file=sys.stderr)
    print(stylesheet, end="")


if __name__ == "__main__":
    main()
