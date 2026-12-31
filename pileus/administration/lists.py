"""What the lists of the administration share: a search, filters, an order and pages.

All of it is in the address, so that a link shows the same list again. A list is short enough
here to be sorted and filtered in Python, where accents and what a page shows are at hand.
"""

from collections import Counter
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from typing import Any

from django.core.paginator import Page, Paginator
from django.http import HttpRequest
from django.utils.functional import cached_property

from pileus.languages import without_accents

# From here, a list has a search.
LONG_LIST = 10
SIZES = (20, 50, 100)
# On each side of the current page, never more places than what a phone can show.
PAGE_SLOTS = 7


@dataclass(frozen=True)
class Filter[T]:
    name: str
    label: str
    # The value of each one, then its label.
    choices: list[tuple[str, str]]
    # The choices that an item answers to.
    values: Callable[[T], Iterable[str]]


@dataclass(frozen=True)
class ShownChoice:
    value: str
    label: str
    is_chosen: bool
    count: int


@dataclass(frozen=True)
class ShownFilter:
    name: str
    label: str
    choices: list[ShownChoice]

    def summary(self) -> str:
        """As the script of Brume writes it when a box is ticked."""
        chosen = [choice.label for choice in self.choices if choice.is_chosen]
        if len(chosen) > 2:
            return f"{chosen[0]} +{len(chosen) - 1}"
        return ", ".join(chosen)


@dataclass(frozen=True)
class Figure:
    """One of the numbers above a list, with what is needed to judge it."""

    label: str
    value: int
    note: str
    # The list of what it counts.
    link: str = ""
    # It calls for action.
    is_bad: bool = False
    is_percentage: bool = False


@dataclass(frozen=True)
class Order:
    """The header of a column that sorts the list."""

    next: str
    # What the browser is told, and empty when another column sorts the list.
    direction: str

    def icon(self) -> str:
        return {"ascending": "arrow-up", "descending": "arrow-down"}.get(
            self.direction, "arrows-sort"
        )


class Listing[T]:
    def __init__(
        self,
        request: HttpRequest,
        items: Iterable[T],
        *,
        words: Callable[[T], Iterable[str]],
        orders: dict[str, Callable[[T], Any]],
        default_order: str,
        filters: Iterable[Filter[T]] = (),
    ) -> None:
        self.parameters = request.GET
        self.everything = list(items)
        self.words = words
        self.order_keys = orders
        # Nothing to choose from is not a filter.
        self.declared = [one for one in filters if one.choices]
        asked = request.GET.get("sort", "")
        self.sort = asked if asked.removeprefix("-") in orders else default_order
        self.query = request.GET.get("q", "").strip()
        self.chosen = {
            one.name: {value for value, _label in one.choices}.intersection(
                request.GET.getlist(one.name)
            )
            for one in self.declared
        }

    @cached_property
    def found(self) -> list[T]:
        wanted = without_accents(self.query).split()
        kept = [
            item
            for item in self.everything
            if self._is_kept(item) and (not wanted or self._matches(item, wanted))
        ]
        name = self.sort.removeprefix("-")
        return sorted(kept, key=self.order_keys[name], reverse=self.sort != name)

    def _is_kept(self, item: T) -> bool:
        """Several choices of one filter add up, several filters narrow each other down."""
        return all(
            not chosen.isdisjoint(one.values(item))
            for one in self.declared
            if (chosen := self.chosen[one.name])
        )

    def _matches(self, item: T, wanted: list[str]) -> bool:
        text = without_accents(" ".join(self.words(item)))
        return all(word in text for word in wanted)

    @cached_property
    def filters(self) -> list[ShownFilter]:
        return [self._shown(one) for one in self.declared]

    def _shown(self, one: Filter[T]) -> ShownFilter:
        counts = Counter(value for item in self.everything for value in one.values(item))
        choices = [
            ShownChoice(value, label, value in self.chosen[one.name], counts[value])
            for value, label in one.choices
        ]
        return ShownFilter(one.name, one.label, choices)

    @property
    def is_filtered(self) -> bool:
        return bool(self.query) or any(self.chosen.values())

    @property
    def shows_filters(self) -> bool:
        return len(self.everything) >= LONG_LIST or self.is_filtered

    @property
    def without_filters(self) -> str:
        """The same list with everything in it: the order and the size are not filters."""
        kept = self.parameters.copy()
        for name in ("q", "page", *(one.name for one in self.declared)):
            kept.pop(name, None)
        return f"?{kept.urlencode()}"

    @property
    def orders(self) -> dict[str, Order]:
        sorted_by = self.sort.removeprefix("-")
        direction = "ascending" if self.sort == sorted_by else "descending"
        return {
            name: Order(f"-{name}", direction)
            if self.sort == name
            else Order(name, direction if name == sorted_by else "")
            for name in self.order_keys
        }

    @property
    def sizes(self) -> tuple[int, ...]:
        """Nothing to choose while the smallest page holds them all."""
        return SIZES if len(self.found) > SIZES[0] else ()

    @property
    def size(self) -> int:
        asked = self.parameters.get("size", "")
        return int(asked) if asked in map(str, SIZES) else SIZES[0]

    @cached_property
    def page(self) -> Page[T]:
        return Paginator(self.found, self.size).get_page(self.parameters.get("page"))

    @property
    def page_numbers(self) -> list[int | None]:
        """The first, the last, the current one and its neighbours. None stands for a gap."""
        last, current = self.page.paginator.num_pages, self.page.number
        if last <= PAGE_SLOTS:
            return list(range(1, last + 1))
        start = min(max(current - 1, 3), last - 4)
        middle: list[int | None] = list(range(start, start + 3))
        before = 2 if start == 3 else None
        after = last - 1 if start == last - 4 else None
        return [1, before, *middle, after, last]
