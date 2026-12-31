"""What is out of the ordinary in the sign-ins. It is shown, and never blocks anyone: the limits on
attempts do that, and a wrong guess here would lock someone out.
"""

from collections import defaultdict
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import StrEnum
from itertools import groupby
from typing import Any

from django.db import connection
from django.http import HttpRequest
from django.utils import timezone

from pileus.accounts.alerts import tell_refused_codes
from pileus.accounts.models import Refusal, SignIn, User
from pileus.clients import client_address
from pileus.places import Place, distance_km, locate

# In one day. The owner is slowed down after five passwords: ten takes some obstinacy.
MANY_PASSWORDS = 10
MANY_CODES = 3
MANY_ACCOUNTS = 10
MANY_UNKNOWN_NAMES = 100
# In one hour.
MANY_SIGN_INS = 10
# Faster than a plane, from one country to another: within a country, a phone is often placed at the
# seat of its operator. The distance is for those who live near a border.
FAR_KM = 500
FAST_KM_PER_HOUR = 800
# Before that, every country is new.
ENOUGH_SIGN_INS = 5


class Kind(StrEnum):
    GUESSED = "guessed"
    REFUSED_CODES = "refused_codes"
    MANY_TARGETS = "many_targets"
    MANY_SIGN_INS = "many_sign_ins"
    IMPOSSIBLE_TRIP = "impossible_trip"
    NEW_COUNTRY = "new_country"


@dataclass(frozen=True)
class Finding:
    kind: Kind
    at: datetime
    # Of attempts or of sign-ins.
    count: int
    # Empty: it is not about one account.
    user: User | None = None
    # The last one is where they came in from.
    places: tuple[Place, ...] = ()


def note_refused_password(request: HttpRequest, user: User | None) -> None:
    """The same work whether or not the account exists, for the answer to take the same time."""
    if not request.user.is_authenticated:
        _count(request, user, Refusal.Method.PASSWORD)


def note_refused_code(
    request: HttpRequest, user: User, reauthentication: bool, **kwargs: Any
) -> None:
    if reauthentication:
        return
    # Whoever gets there knows the password, so nobody else can cause this mail.
    if _count(request, user, Refusal.Method.CODE) == MANY_CODES:
        tell_refused_codes(request, user)


def _count(request: HttpRequest, user: User | None, method: Refusal.Method) -> int:
    """In one statement, so that the first refusal of the day looks like the others."""
    now = timezone.now()
    with connection.cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO accounts_refusal (day, user_id, method, count, last_at, last_address)
            VALUES (%s, %s, %s, 1, %s, %s)
            ON CONFLICT DO UPDATE SET
                count = count + 1,
                last_at = excluded.last_at,
                last_address = excluded.last_address
            RETURNING count
            """,
            [
                connection.ops.adapt_datefield_value(timezone.localdate(now)),
                user.pk if user else None,
                method.value,
                connection.ops.adapt_datetimefield_value(now),
                client_address(request),
            ],
        )
        count: int = cursor.fetchone()[0]
    return count


def findings(since: datetime, until: datetime) -> list[Finding]:
    """The most recent first."""
    refusals = Refusal.objects.filter(last_at__range=(since, until)).select_related("user")
    # All of them: the older ones tell which countries are usual, and where a burst begins.
    sign_ins = list(SignIn.objects.select_related("user").order_by("user", "at"))
    from_sign_ins = (*_guessed(sign_ins), *_bursts(sign_ins), *_trips(sign_ins))
    found = [
        *_from_refusals(refusals),
        *(finding for finding in from_sign_ins if since <= finding.at <= until),
    ]
    return sorted(found, key=lambda finding: finding.at, reverse=True)


def _from_refusals(refusals: Iterable[Refusal]) -> Iterator[Finding]:
    by_day = defaultdict(list)
    for refusal in refusals:
        if refusal.method == Refusal.Method.PASSWORD:
            by_day[refusal.day].append(refusal)
        elif refusal.count >= MANY_CODES:
            yield Finding(Kind.REFUSED_CODES, refusal.last_at, refusal.count, refusal.user)
    for passwords in by_day.values():
        known = sum(1 for refusal in passwords if refusal.user)
        unknown = sum(refusal.count for refusal in passwords if not refusal.user)
        if known >= MANY_ACCOUNTS or unknown >= MANY_UNKNOWN_NAMES:
            last_at = max(refusal.last_at for refusal in passwords)
            yield Finding(Kind.MANY_TARGETS, last_at, sum(refusal.count for refusal in passwords))


def _guessed(sign_ins: Iterable[SignIn]) -> Iterator[Finding]:
    """The first sign-in of each day that comes after many refusals. A passkey cannot be guessed."""
    seen = set()
    for one in sign_ins:
        if one.method == SignIn.Method.PASSKEY or one.refused_before < MANY_PASSWORDS:
            continue
        if (day := (one.user_id, timezone.localdate(one.at))) not in seen:
            seen.add(day)
            yield Finding(Kind.GUESSED, one.at, one.refused_before, one.user)


def _bursts(sign_ins: Iterable[SignIn]) -> Iterator[Finding]:
    """One for each account and day at most, however long it lasts."""
    for _user, group in groupby(sign_ins, lambda one: one.user_id):
        of_one = list(group)
        seen = set()
        for first, last in zip(of_one, of_one[MANY_SIGN_INS - 1 :], strict=False):
            if last.at - first.at > timedelta(hours=1):
                continue
            if (day := timezone.localdate(last.at)) not in seen:
                seen.add(day)
                yield Finding(Kind.MANY_SIGN_INS, last.at, MANY_SIGN_INS, last.user)


def _trips(sign_ins: Iterable[SignIn]) -> Iterator[Finding]:
    for _user, group in groupby(sign_ins, lambda one: one.user_id):
        located = [(one, place) for one in group if (place := locate(one.address))]
        countries: list[str] = []
        for number, (sign_in, place) in enumerate(located):
            if number:
                before, former_place = located[number - 1]
                hours = (sign_in.at - before.at) / timedelta(hours=1)
                km = distance_km(former_place, place)
                abroad = place.country_code != former_place.country_code
                if abroad and km >= FAR_KM and km >= FAST_KM_PER_HOUR * hours:
                    places = (former_place, place)
                    yield Finding(Kind.IMPOSSIBLE_TRIP, sign_in.at, 2, sign_in.user, places)
                elif number >= ENOUGH_SIGN_INS and place.country_code not in countries:
                    yield Finding(Kind.NEW_COUNTRY, sign_in.at, 1, sign_in.user, (place,))
            countries.append(place.country_code)
