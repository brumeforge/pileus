"""Everyone's sign-ins, and those that are out of the ordinary."""

from collections import Counter
from dataclasses import dataclass
from datetime import MAXYEAR, MINYEAR, date, datetime, time, timedelta
from urllib.parse import urlencode

from django.conf import settings
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.urls import reverse
from django.utils import timezone
from django.utils.formats import date_format
from django.utils.translation import gettext as _
from django.utils.translation import ngettext

from pileus.accounts.browsers import SIGN_INS_KEPT, device_name
from pileus.accounts.models import Refusal, SignIn, User
from pileus.accounts.watch import Finding, Kind, findings
from pileus.administration.lists import Figure, Filter, Listing
from pileus.http import UserRequest
from pileus.languages import in_order
from pileus.places import OLD, Place, are_old, locate

DAYS_SHOWN = 7


@dataclass(frozen=True)
class Shortcut:
    label: str
    start: date


class Period:
    def __init__(self, request: HttpRequest) -> None:
        self.today = timezone.localdate()
        self.shortcuts = [
            Shortcut(_("Today"), self.today),
            *(
                Shortcut(
                    _("Last %(days)d days") % {"days": days}, self.today - timedelta(days=days - 1)
                )
                for days in (DAYS_SHOWN, 30, SIGN_INS_KEPT.days)
            ),
        ]
        first_shown = self.today - timedelta(days=DAYS_SHOWN - 1)
        self.start = _day(request.GET.get("from", "")) or first_shown
        self.end = _day(request.GET.get("to", "")) or self.today

    @property
    def label(self) -> str:
        for shortcut in self.shortcuts:
            if (shortcut.start, self.today) == (self.start, self.end):
                return shortcut.label
        dates = {"start": date_format(self.start), "end": date_format(self.end)}
        return _("%(start)s to %(end)s") % dates

    @property
    def since(self) -> datetime:
        return timezone.make_aware(datetime.combine(self.start, time.min))

    @property
    def until(self) -> datetime:
        return timezone.make_aware(datetime.combine(self.end, time.max))


def _day(text: str) -> date | None:
    try:
        day = date.fromisoformat(text)
    except ValueError:
        return None
    # At either end of the calendar, the same instant in UTC may not exist.
    return day if MINYEAR < day.year < MAXYEAR else None


@dataclass(frozen=True)
class Attempt:
    """A sign-in, or what was refused to one account in a day."""

    person: User | None
    at: datetime
    # One or the other: what let them in, or what was refused.
    accepted: SignIn.Method | None
    refused: Refusal.Method | None
    count: int
    text: str
    device: str
    address: str

    def place(self) -> Place | None:
        return locate(self.address)


@dataclass(frozen=True)
class Unusual:
    person: User | None
    at: datetime
    title: str
    text: str
    is_serious: bool
    link: str


def _attempts(period: Period) -> list[Attempt]:
    between = (period.since, period.until)
    sign_ins = SignIn.objects.filter(at__range=between).select_related("user")
    refusals = Refusal.objects.filter(last_at__range=between).select_related("user")
    return [
        *(
            Attempt(
                one.user,
                one.at,
                SignIn.Method(one.method),
                None,
                1,
                _("Accepted: %(proof)s") % {"proof": one.get_method_display()},
                device_name(one.user_agent),
                one.address,
            )
            for one in sign_ins
        ),
        *(
            Attempt(
                one.user,
                one.last_at,
                None,
                Refusal.Method(one.method),
                one.count,
                _refused(one),
                "",
                one.last_address,
            )
            for one in refusals
        ),
    ]


def _refused(refusal: Refusal) -> str:
    if refusal.method == Refusal.Method.CODE:
        text = ngettext("%(count)d code refused", "%(count)d codes refused", refusal.count)
    else:
        text = ngettext("%(count)d password refused", "%(count)d passwords refused", refusal.count)
    return text % {"count": refusal.count}


def _filters() -> list[Filter[Attempt]]:
    people = sorted(User.objects.all(), key=lambda person: in_order(person.label()))
    return [
        Filter(
            "person",
            _("Person"),
            [
                *((str(person.pk), person.label()) for person in people),
                ("unknown", _("Unknown username")),
            ],
            lambda attempt: [str(attempt.person.pk) if attempt.person else "unknown"],
        ),
        Filter(
            "result",
            _("Result"),
            [
                ("accepted", _("Accepted")),
                (Refusal.Method.PASSWORD.value, _("Password refused")),
                (Refusal.Method.CODE.value, _("Code refused")),
            ],
            lambda attempt: [attempt.refused.value if attempt.refused else "accepted"],
        ),
    ]


def _unusual(finding: Finding) -> Unusual:
    title, text, is_serious = {
        Kind.GUESSED: (
            _("After refusals"),
            _("%(count)d passwords refused, then a sign-in on %(date)s."),
            True,
        ),
        Kind.REFUSED_CODES: (
            _("Wrong codes"),
            _("The right password, then %(count)d wrong codes on %(date)s."),
            True,
        ),
        Kind.MANY_TARGETS: (
            _("Many attempts"),
            _("%(count)d passwords refused on %(date)s, for several accounts or unknown ones."),
            False,
        ),
        Kind.MANY_SIGN_INS: (
            _("Many sign-ins"),
            _("%(count)d sign-ins within an hour, on %(date)s."),
            False,
        ),
        Kind.IMPOSSIBLE_TRIP: (
            _("Far apart"),
            _("From %(first_place)s to %(last_place)s on %(date)s, faster than a plane."),
            False,
        ),
        Kind.NEW_COUNTRY: (
            _("New country"),
            _("A first sign-in from %(last_place)s on %(date)s."),
            False,
        ),
    }[finding.kind]
    at = timezone.localtime(finding.at)
    names = {"count": finding.count, "date": date_format(at)}
    if finding.places:
        names |= {"first_place": finding.places[0], "last_place": finding.places[-1]}
    may_begin_the_day_before = finding.kind in (Kind.IMPOSSIBLE_TRIP, Kind.MANY_SIGN_INS)
    start = at.date() - timedelta(days=1 if may_begin_the_day_before else 0)
    query = {"from": start.isoformat(), "to": at.date().isoformat()}
    if finding.user:
        query["person"] = str(finding.user.pk)
    else:
        query["result"] = Refusal.Method.PASSWORD.value
    link = f"{reverse('watch')}?{urlencode(query)}"
    return Unusual(finding.user, finding.at, title, text % names, is_serious, link)


@dataclass(frozen=True)
class Day:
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


def _figures(attempts: list[Attempt]) -> list[Figure]:
    accepted = [attempt for attempt in attempts if attempt.accepted]
    refused = sum(attempt.count for attempt in attempts if attempt.refused)
    people = len({attempt.person for attempt in accepted})
    alone = sum(1 for attempt in accepted if attempt.accepted == SignIn.Method.PASSWORD)
    return [
        Figure(
            _("Sign-ins"),
            len(accepted),
            ngettext("by %(count)d person", "by %(count)d people", people) % {"count": people},
        ),
        Figure(
            _("Refusals"),
            refused,
            _("%(share)d%% of the attempts") % {"share": _percentage(refused, len(accepted))},
        ),
        Figure(
            _("With a password alone"),
            alone,
            _("%(share)d%% of the sign-ins") % {"share": _percentage(alone, len(accepted) - alone)},
        ),
    ]


def _percentage(part: int, others: int) -> int:
    return round(100 * part / (part + others)) if part else 0


def _by_day(attempts: list[Attempt], period: Period) -> list[Day]:
    """Every day of the period, those where nothing happened too, but none before what is kept."""
    accepted: Counter[date] = Counter()
    refused: Counter[date] = Counter()
    for attempt in attempts:
        counts = refused if attempt.refused else accepted
        counts[timezone.localdate(attempt.at)] += attempt.count
    first = max(period.start, period.shortcuts[-1].start)
    length = (min(period.end, period.today) - first).days + 1
    days = [first + timedelta(days=number) for number in range(length)]
    return [Day(day, accepted[day], refused[day]) for day in days]


def _shares(attempts: list[Attempt]) -> list[Share]:
    """The most used first."""
    counts = Counter(attempt.accepted for attempt in attempts if attempt.accepted)
    total = counts.total()
    return [
        Share(
            list(SignIn.Method).index(method) + 1,
            str(method.label),
            count,
            _percentage(count, total - count),
        )
        for method, count in counts.most_common()
    ]


def watch(request: UserRequest) -> HttpResponse:
    period = Period(request)
    listing = Listing(
        request,
        _attempts(period),
        words=lambda attempt: (attempt.address, attempt.device),
        orders={
            "date": lambda attempt: attempt.at,
            "person": lambda attempt: in_order(attempt.person.label()) if attempt.person else "",
        },
        default_order="-date",
        filters=_filters(),
    )
    # The page only shows them above the whole list.
    unusual = [] if listing.is_filtered else findings(period.since, period.until)
    context = {
        "listing": listing,
        "period": period,
        "longest": period.shortcuts[-1],
        "figures": _figures(listing.found),
        "days_shown": _by_day(listing.found, period),
        "shares": _shares(listing.found),
        "unusual": [_unusual(one) for one in unusual],
        "days": SIGN_INS_KEPT.days,
        "has_places": settings.PLACES is not None,
        "places_are_old": are_old(),
        "days_before_old": OLD.days,
    }
    return render(request, "administration/watch.html", context)
