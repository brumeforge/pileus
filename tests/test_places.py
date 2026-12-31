import os
import time
from pathlib import Path
from typing import Any

import pytest
from django.utils import translation

from pileus import config
from pileus.places import Place, are_old, distance_km, locate
from tests.conftest import write_places
from tests.test_config import MINIMAL, problems


@pytest.mark.parametrize(
    ("address", "language", "expected"),
    [
        ("203.0.113.7", "fr", "Île-de-France, France"),
        ("2001:db8::1", "fr", "Berlin, Allemagne"),
        ("2001:db8::1", "en", "Berlin, Germany"),
        # A language that the file does not have.
        ("2001:db8::1", "nl", "Berlin, Germany"),
        ("192.168.1.10", "fr", "None"),
        # The file knows it, but not where it is.
        ("198.18.0.1", "fr", "None"),
    ],
)
@pytest.mark.usefixtures("places")
def test_an_address_has_a_rough_place(address: str, language: str, expected: str) -> None:
    with translation.override(language):
        assert str(locate(address)) == expected


def test_without_a_file_nothing_has_a_place() -> None:
    assert locate("203.0.113.7") is None


def test_a_new_file_is_read_at_once(places: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    assert locate("203.0.113.7")
    monkeypatch.setattr("tests.conftest.PLACES", {})
    os.replace(write_places(places.with_name("new.mmdb")), places)
    assert locate("203.0.113.7") is None


def test_a_file_that_is_gone_does_not_break_the_pages(
    places: Path, caplog: pytest.LogCaptureFixture
) -> None:
    places.write_bytes(b"not a database")
    assert locate("203.0.113.7") is None
    places.unlink()
    assert locate("203.0.113.7") is None
    assert caplog.text.count("the sign-ins have no place") == 2


def test_an_old_file_is_told(places: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    now = time.time()
    for days, expected in ((59, False), (61, True)):
        monkeypatch.setattr("pileus.places.time", lambda days=days: now + days * 24 * 3600)
        assert are_old() is expected
    places.unlink()
    assert not are_old()


def test_the_distance_between_two_places() -> None:
    def at(latitude: float, longitude: float) -> Place:
        return Place("", latitude, longitude, ())

    paris, sydney = at(48.8566, 2.3522), at(-33.8688, 151.2093)
    assert distance_km(paris, sydney) == pytest.approx(16_960, abs=20)
    assert distance_km(paris, paris) == 0
    # Across the line where the date changes.
    assert distance_km(at(0, 179.5), at(0, -179.5)) == pytest.approx(111, abs=1)


def test_the_file_is_checked_at_start(tmp_path: Path) -> None:
    path = tmp_path / "city.mmdb"
    refusal = "PILEUS_PLACES is not a readable MMDB file"
    assert refusal in problems(PILEUS_PLACES=str(path))
    path.write_text("nothing")
    assert refusal in problems(PILEUS_PLACES=str(path))
    write_places(path, "GeoLite2-City")
    assert "must be the city database of DB-IP" in problems(PILEUS_PLACES=str(path))
    write_places(path)
    loaded: Any = config.load(MINIMAL | {"PILEUS_PLACES": str(path)})
    assert loaded.places == path
