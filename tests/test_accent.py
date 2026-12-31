import re

import pytest

from pileus.accent import contrast, parse_accent
from pileus.config import Config
from pileus.settings import BASE_DIR

BRUME = (BASE_DIR / "static/brume/brume.css").read_text()


def rgb(colour: str) -> tuple[int, int, int]:
    return int(colour[1:3], 16), int(colour[3:5], 16), int(colour[5:7], 16)


def grounds() -> tuple[list[str], list[str]]:
    """What Brume writes on, in the light then in the dark theme."""
    found = re.findall(r"--(?:canvas|ground|ground-muted): light-dark\((.+?), (.+?)\)", BRUME)
    assert len(found) == 3
    return [light for light, _ in found], [dark for _, dark in found]


def test_the_contrast_is_the_one_of_wcag() -> None:
    assert contrast((0, 0, 0), (255, 255, 255)) == pytest.approx(21)
    assert contrast(rgb("#767676"), (255, 255, 255)) == pytest.approx(4.54, abs=0.01)


def test_the_default_accent_is_the_one_of_the_logo() -> None:
    [colour] = re.findall(r'\[data-accent="pileus"\] {\s+--accent: light-dark\((.+?),', BRUME)
    assert Config.__dataclass_fields__["accent"].metadata["default"] == colour
    assert parse_accent(colour.upper()).light == colour


@pytest.mark.parametrize(
    "colour", ["#cb492c", "#2f62c4", "#0d7a5f", "#000000", "#0000ff", "#b00020", "#767676"]
)
def test_an_accepted_accent_is_readable_everywhere_it_is_used(colour: str) -> None:
    accent = parse_accent(colour)
    light, dark = grounds()
    for button in (accent.light, accent.dark):
        assert contrast(rgb(button), (255, 255, 255)) >= 4.5
    for ground in dark:
        assert contrast(rgb(accent.dark), rgb(ground)) >= 3
    for ground in [*light, accent.selection_light]:
        assert contrast(rgb(accent.link_light), rgb(ground)) >= 4.5
    for ground in [*dark, accent.selection_dark]:
        assert contrast(rgb(accent.link_dark), rgb(ground)) >= 4.5


@pytest.mark.parametrize("colour", ["#2f81f7", "#f59e0b", "#ffffff"])
def test_a_pale_accent_is_refused_with_a_shade_that_works(colour: str) -> None:
    with pytest.raises(ValueError, match="too light") as refusal:
        parse_accent(colour)
    suggestion = str(refusal.value).split()[-3]
    assert parse_accent(suggestion).light == suggestion


@pytest.mark.parametrize("colour", ["blue", "#fff", "2f62c4", "#2f62c4; }", "#2f62cg"])
def test_an_accent_that_is_not_a_colour_is_refused(colour: str) -> None:
    with pytest.raises(ValueError, match="must be a colour"):
        parse_accent(colour)
