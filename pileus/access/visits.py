"""Who used which application on which day, to tell which ones are of use."""

import logging
from datetime import timedelta

from django.core.cache import cache
from django.db import DatabaseError
from django.db.models import F, QuerySet
from django.utils import timezone

from pileus.access.models import Application, Visit
from pileus.accounts.models import User

# As the sign-ins.
VISITS_KEPT = timedelta(days=90)
ONE_DAY = 24 * 3600

logger = logging.getLogger(__name__)


def note_visit(application: Application, user: User) -> None:
    today = timezone.localdate()
    # Every image of a page asks the gate: only the first of the day is written.
    key = f"visit:{today}:{application.pk}:{user.pk}"
    if not cache.add(key, True, timeout=ONE_DAY):
        return
    try:
        Visit.objects.bulk_create(
            [Visit(day=today, application=application, user=user)], ignore_conflicts=True
        )
        Visit.objects.filter(day__lte=today - VISITS_KEPT).delete()
    except DatabaseError:
        # A figure is not worth closing an application: the next request tries again.
        logger.exception("A visit could not be noted")
        cache.delete(key)


def current_visits() -> QuerySet[Visit]:
    """Of those who can still open the application: the others no longer use it."""
    return Visit.objects.filter(
        user__is_active=True, user__groups__rule__application=F("application")
    )
