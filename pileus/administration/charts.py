"""What the charts of the sign-ins and of the statistics draw."""

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date
from operator import itemgetter

from django.utils.translation import gettext as _
from django.utils.translation import ngettext

from pileus.accounts.models import SignIn
from pileus.administration.lists import Figure


@dataclass(frozen=True)
class Day:
    """What was accepted and refused."""

    date: date
    accepted: int
    refused: int


@dataclass(frozen=True)
class Share:
    # Of the colour: a proof keeps its own, whatever comes first.
    series: int
    label: str
    count: int
    percentage: int


def percentage(part: int, total: int) -> int:
    return round(100 * part / total) if total else 0


def shares(counts: Mapping[SignIn.Method, int], labels: Mapping[SignIn.Method, str]) -> list[Share]:
    """The largest first, without the empty ones."""
    series = {method: number for number, method in enumerate(SignIn.Method, 1)}
    total = sum(counts.values())
    largest = sorted(counts.items(), key=itemgetter(1), reverse=True)
    return [
        Share(series[method], labels[method], count, percentage(count, total))
        for method, count in largest
        if count
    ]


def shares_of_methods(counts: Mapping[SignIn.Method, int]) -> list[Share]:
    return shares(counts, {method: str(method.label) for method in SignIn.Method})


def figures_of_sign_ins(accepted: int, people: int, refused: int) -> list[Figure]:
    return [
        Figure(
            _("Sign-ins"),
            accepted,
            ngettext("by %(count)d person", "by %(count)d people", people) % {"count": people},
        ),
        Figure(
            _("Refusals"),
            refused,
            _("%(share)d%% of the attempts") % {"share": percentage(refused, refused + accepted)},
        ),
    ]
