"""The period that is chosen above the sign-ins and the statistics."""

from dataclasses import dataclass
from datetime import MAXYEAR, MINYEAR, date, datetime, time, timedelta

from django.http import HttpRequest
from django.utils import timezone
from django.utils.formats import date_format
from django.utils.translation import gettext as _

from pileus.accounts.browsers import SIGN_INS_KEPT


@dataclass(frozen=True)
class Shortcut:
    label: str
    start: date


class Period:
    """The days that a page is about, as its address says."""

    def __init__(self, request: HttpRequest, days_shown: int) -> None:
        self.today = timezone.localdate()
        self.shortcuts = [
            Shortcut(_("Today"), self.today),
            *(
                Shortcut(
                    _("Last %(days)d days") % {"days": days}, self.today - timedelta(days=days - 1)
                )
                for days in (7, 30, SIGN_INS_KEPT.days)
            ),
        ]
        first_shown = self.today - timedelta(days=days_shown - 1)
        self.start = _day(request.GET.get("from", "")) or first_shown
        self.end = _day(request.GET.get("to", "")) or self.today

    def days(self) -> list[date]:
        """Without those that are no longer kept, nor those to come."""
        first = max(self.start, self.shortcuts[-1].start)
        length = (min(self.end, self.today) - first).days + 1
        return [first + timedelta(days=number) for number in range(length)]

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
