"""How the portal is used: the sign-ins, the applications and the accounts."""

from collections import Counter
from dataclasses import dataclass, replace
from datetime import date

from django.db.models import Count, Sum
from django.db.models.functions import TruncDate
from django.http import HttpResponse
from django.shortcuts import render
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext as _

from pileus.access.models import Application
from pileus.access.visits import current_visits
from pileus.accounts.models import Refusal, SignIn, User
from pileus.administration.charts import (
    Day,
    Share,
    figures_of_sign_ins,
    shares,
    shares_of_methods,
)
from pileus.administration.lists import Figure
from pileus.administration.people import LONG_AWAY, Row, figures_of_people, rows_of_people
from pileus.administration.period import Period
from pileus.http import UserRequest

DAYS_SHOWN = 30
# Beyond, a ranking is a list, and there is a page for it.
MOST_RANKED = 8


@dataclass(frozen=True)
class Use:
    """How many people used the applications that day."""

    date: date
    people: int


@dataclass(frozen=True)
class Absence:
    person: User
    days: int


def statistics(request: UserRequest) -> HttpResponse:
    period = Period(request, DAYS_SHOWN)
    rows = [row for row in rows_of_people() if row.user.is_active]
    absences = _absences(rows)
    days = _sign_ins_by_day(period)
    context = {
        "period": period,
        "figures": _figures(period, days, rows),
        "days_shown": days,
        "shares": _methods(period),
        "has_applications": Application.objects.exists(),
        "uses": _uses(period),
        "applications": _most_used(period),
        "protections": _protections(rows),
        "absences": absences[:MOST_RANKED],
        "absent": len(absences),
        "days_away": LONG_AWAY.days,
    }
    return render(request, "administration/statistics.html", context)


def _figures(period: Period, days: list[Day], rows: list[Row]) -> list[Figure]:
    people = SignIn.objects.filter(at__range=(period.since, period.until)).values("user")
    *_others, protected, unused = figures_of_people(rows)
    return [
        *figures_of_sign_ins(
            sum(day.accepted for day in days),
            people.distinct().count(),
            sum(day.refused for day in days),
        ),
        *(replace(one, link=reverse("people") + one.link) for one in (protected, unused)),
    ]


def _sign_ins_by_day(period: Period) -> list[Day]:
    between = (period.since, period.until)
    sign_ins = SignIn.objects.filter(at__range=between).values_list(TruncDate("at"))
    refusals = Refusal.objects.filter(last_at__range=between).values_list(TruncDate("last_at"))
    accepted = dict(sign_ins.order_by().annotate(Count("pk")))
    refused = dict(refusals.order_by().annotate(Sum("count")))
    return [Day(day, accepted.get(day, 0), refused.get(day, 0)) for day in period.days()]


def _methods(period: Period) -> list[Share]:
    sign_ins = SignIn.objects.filter(at__range=(period.since, period.until))
    counts = sign_ins.order_by().values_list("method").annotate(Count("pk"))
    return shares_of_methods({SignIn.Method(method): count for method, count in counts})


def _uses(period: Period) -> list[Use]:
    visits = current_visits().filter(day__range=(period.start, period.end))
    people = dict(visits.values_list("day").annotate(Count("user", distinct=True)))
    return [Use(day, people.get(day, 0)) for day in period.days()]


def _most_used(period: Period) -> list[tuple[Application, int]]:
    visits = current_visits().filter(day__range=(period.start, period.end))
    people = Counter(
        dict(visits.values_list("application").annotate(Count("user", distinct=True)))
    ).most_common(MOST_RANKED)
    applications = Application.objects.in_bulk([pk for pk, _count in people])
    return [(applications[pk], count) for pk, count in people]


def _protections(rows: list[Row]) -> list[Share]:
    """With the strongest proof of each account, in the colour that it has among the sign-ins."""
    method = SignIn.Method
    counts = Counter(
        method.PASSKEY if row.has_passkey else method.APP if row.has_app else method.PASSWORD
        for row in rows
    )
    labels = {
        method.PASSKEY: _("Passkey"),
        method.APP: _("Authenticator app"),
        method.PASSWORD: _("No second factor"),
    }
    return shares(counts, labels)


def _absences(rows: list[Row]) -> list[Absence]:
    """The accounts that nobody uses, the longest unused first."""
    now = timezone.now()
    absences = [
        Absence(row.user, (now - row.user.last_login).days)
        for row in rows
        if row.user.last_login and row.user.last_login < now - LONG_AWAY
    ]
    return sorted(absences, key=lambda absence: absence.days, reverse=True)
