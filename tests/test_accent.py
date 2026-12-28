import pytest

from pileus.accent import Accent, contrast, parse_accent


def rgb(colour: str) -> tuple[int, int, int]:
    return int(colour[1:3], 16), int(colour[3:5], 16), int(colour[5:7], 16)


def test_the_contrast_is_the_one_of_wcag() -> None:
    assert contrast((0, 0, 0), (255, 255, 255)) == pytest.approx(21)
    assert contrast(rgb("#767676"), (255, 255, 255)) == pytest.approx(4.54, abs=0.01)


def test_the_default_accent_gives_a_shade_for_each_theme() -> None:
    assert parse_accent("#2F62C4") == Accent("#2f62c4", "#84a2dc")


@pytest.mark.parametrize("colour", ["#2f62c4", "#0d7a5f", "#000000", "#0000ff", "#b00020"])
def test_an_accepted_accent_is_readable_everywhere_it_is_used(colour: str) -> None:
    accent = parse_accent(colour)
    for page in ("#f4f5f7", "#ffffff"):
        assert contrast(rgb(accent.light), rgb(page)) >= 4.5
    for page in ("#0f1115", "#171a20", "#20242c"):
        assert contrast(rgb(accent.dark), rgb(page)) >= 4.5


@pytest.mark.parametrize("colour", ["#2f81f7", "#f59e0b", "#5e6ad2", "#ffffff"])
def test_a_pale_accent_is_refused_with_a_shade_that_works(colour: str) -> None:
    with pytest.raises(ValueError, match="too light") as refusal:
        parse_accent(colour)
    suggestion = str(refusal.value).split()[-3]
    assert parse_accent(suggestion).light == suggestion


@pytest.mark.parametrize("colour", ["blue", "#fff", "2f62c4", "#2f62c4; }", "#2f62cg"])
def test_an_accent_that_is_not_a_colour_is_refused(colour: str) -> None:
    with pytest.raises(ValueError, match="must be a colour"):
        parse_accent(colour)
