import re
import runpy

import pytest

from pileus.accent import parse_accent, shades
from pileus.config import Config
from pileus.settings import BASE_DIR

BRUME = (BASE_DIR / "static/brume/brume.css").read_text()


contrast = runpy.run_path(str(BASE_DIR / "static/brume/accent.py"))["contrast"]


def grounds() -> tuple[list[str], list[str]]:
    """What Brume writes on, in the light then in the dark theme."""
    found = re.findall(r"--(?:canvas|ground|ground-muted): light-dark\((.+?), (.+?)\)", BRUME)
    assert len(found) == 3
    return [light for light, _ in found], [dark for _, dark in found]


def test_the_contrast_is_the_one_of_wcag() -> None:
    assert contrast("#000000", "#ffffff") == pytest.approx(21)
    assert contrast("#767676", "#ffffff") == pytest.approx(4.54, abs=0.01)


def test_the_default_accent_is_the_one_of_the_logo() -> None:
    [colour] = re.findall(r'\[data-accent="pileus"\] {\s+--accent: light-dark\((.+?),', BRUME)
    assert Config.__dataclass_fields__["accent"].metadata["default"] == colour
    assert parse_accent(colour.upper()) == colour


@pytest.mark.parametrize(
    "colour", ["#cb492c", "#2f62c4", "#0d7a5f", "#000000", "#0000ff", "#b00020", "#767676"]
)
def test_an_accepted_accent_is_readable_everywhere_it_is_used(colour: str) -> None:
    accent, link, selection = (
        shades(parse_accent(colour))[role] for role in ("accent", "link", "selection")
    )
    assert accent[0] == colour
    for theme, theme_grounds in enumerate(grounds()):
        assert contrast(accent[theme], "#ffffff") >= 4.5
        for ground in (*theme_grounds, selection[theme]):
            assert contrast(link[theme], ground) >= 4.5
    for ground in grounds()[1]:
        assert contrast(accent[1], ground) >= 3


@pytest.mark.parametrize("colour", ["#2f81f7", "#f59e0b", "#ffffff"])
def test_a_pale_accent_is_refused_with_a_shade_that_works(colour: str) -> None:
    with pytest.raises(ValueError, match="too light") as refusal:
        parse_accent(colour)
    suggestion = str(refusal.value).split()[-3]
    assert parse_accent(suggestion) == suggestion


@pytest.mark.parametrize("colour", ["blue", "#fff", "2f62c4", "#2f62c4; }", "#2f62cg"])
def test_an_accent_that_is_not_a_colour_is_refused(colour: str) -> None:
    with pytest.raises(ValueError, match="must be a colour"):
        parse_accent(colour)
