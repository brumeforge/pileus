"""Roughly where an address is, from a file on this server: no address leaves it."""

import logging
from dataclasses import dataclass
from functools import lru_cache
from math import asin, cos, radians, sin, sqrt
from pathlib import Path
from typing import Any

import maxminddb
from django.conf import settings
from django.utils.translation import get_language

logger = logging.getLogger(__name__)

EARTH_RADIUS_KM = 6371


@dataclass(frozen=True)
class Place:
    country_code: str
    latitude: float
    longitude: float
    # The region, then the country. Never the city, which is too often wrong.
    names: tuple[dict[str, str], ...]

    def __str__(self) -> str:
        language = get_language() or "en"
        return ", ".join(names.get(language) or names["en"] for names in self.names)


def locate(address: str) -> Place | None:
    """Nothing for the addresses of a home network, or without the file."""
    if settings.PLACES is None:
        return None
    try:
        # The file is replaced each month.
        found: Any = _open(settings.PLACES, settings.PLACES.stat().st_mtime_ns).get(address)
    except OSError, ValueError, maxminddb.InvalidDatabaseError:
        logger.warning("%s cannot be read: the sign-ins have no place.", settings.PLACES)
        return None
    if not found or not {"country", "location"} <= found.keys():
        return None
    regions = [region["names"] for region in found.get("subdivisions", [])[:1]]
    return Place(
        found["country"]["iso_code"],
        found["location"]["latitude"],
        found["location"]["longitude"],
        (*regions, found["country"]["names"]),
    )


@lru_cache(maxsize=1)
def _open(path: Path, modified_at: int) -> maxminddb.Reader:
    return maxminddb.open_database(path)


def distance_km(one: Place, other: Place) -> float:
    """As the crow flies: https://en.wikipedia.org/wiki/Haversine_formula"""
    latitudes = radians(one.latitude), radians(other.latitude)
    half_height = sin((latitudes[1] - latitudes[0]) / 2)
    half_width = sin(radians(other.longitude - one.longitude) / 2)
    chord = half_height**2 + cos(latitudes[0]) * cos(latitudes[1]) * half_width**2
    return 2 * EARTH_RADIUS_KM * asin(sqrt(chord))
