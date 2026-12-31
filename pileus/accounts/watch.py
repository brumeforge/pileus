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

from django.db import transaction
from django.db.models import F
from django.http import HttpRequest
from django.utils import timezone

from pileus.accounts.alerts import tell_refused_codes
from pileus.accounts.models import Refusal, SignIn, User
from pileus.clients import client_address

# In one day. The owner is slowed down after five passwords: ten takes some obstinacy.
MANY_PASSWORDS = 10
MANY_CODES = 3
MANY_ACCOUNTS = 10
MANY_UNKNOWN_NAMES = 100
# In one hour.
MANY_SIGN_INS = 10


class Kind(StrEnum):
    GUESSED = "guessed"
    REFUSED_CODES = "refused_codes"
    MANY_TARGETS = "many_targets"
    MANY_SIGN_INS = "many_sign_ins"


@dataclass(frozen=True)
class Finding:
    kind: Kind
    at: datetime
    count: int
    # Empty: it is not about one account.
    user: User | None = None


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


@transaction.atomic
def _count(request: HttpRequest, user: User | None, method: Refusal.Method) -> int:
    now = timezone.now()
    seen = {"last_at": now, "last_address": client_address(request)}
    refusal, _created = Refusal.objects.get_or_create(
        day=timezone.localdate(now), user=user, method=method, defaults=seen
    )
    Refusal.objects.filter(pk=refusal.pk).update(count=F("count") + 1, **seen)
    return refusal.count + 1


def findings(since: datetime) -> list[Finding]:
    """The most recent first."""
    refusals = Refusal.objects.filter(last_at__gte=since).select_related("user")
    sign_ins = SignIn.objects.filter(at__gte=since).select_related("user").order_by("user", "at")
    found = [*_from_refusals(refusals), *_guessed(sign_ins), *_bursts(sign_ins)]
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
        day = one.user_id, timezone.localdate(one.at)
        guessable = one.method != SignIn.Method.PASSKEY
        if guessable and one.refused_before >= MANY_PASSWORDS and day not in seen:
            seen.add(day)
            yield Finding(Kind.GUESSED, one.at, one.refused_before, one.user)


def _bursts(sign_ins: Iterable[SignIn]) -> Iterator[Finding]:
    """One for each account and day at most, however long it lasts."""
    for _key, group in groupby(sign_ins, lambda one: (one.user_id, timezone.localdate(one.at))):
        of_the_day = list(group)
        last = MANY_SIGN_INS - 1
        for first, tenth in zip(of_the_day, of_the_day[last:], strict=False):
            if tenth.at - first.at <= timedelta(hours=1):
                latest = of_the_day[-1]
                yield Finding(Kind.MANY_SIGN_INS, latest.at, len(of_the_day), latest.user)
                break
