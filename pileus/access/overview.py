"""Who can open what, and which groups explain it."""

from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass

from django.contrib.auth.models import Group
from django.db.models import Prefetch

from pileus.access.models import Application, Level, Rule
from pileus.accounts.models import User
from pileus.languages import in_order


@dataclass(frozen=True)
class Access[T]:
    subject: T
    level: Level
    # The strictest, which decides, comes first.
    groups: list[Group]


def applications_of(user: User) -> list[Access[Application]]:
    if not user.is_active:
        return []
    rules = Rule.objects.filter(group__user=user).select_related("application", "group")
    found = _sum_up((rule.application, rule) for rule in rules)
    return sorted(found, key=lambda access: in_order(access.subject.name))


def people_of(application: Application) -> list[Access[User]]:
    people = Prefetch("group__user_set", User.objects.filter(is_active=True))
    rules = application.rules.select_related("group").prefetch_related(people)
    found = _sum_up((person, rule) for rule in rules for person in rule.group.user_set.all())
    return sorted(found, key=lambda access: in_order(access.subject.label()))


def _sum_up[T](found: Iterable[tuple[T, Rule]]) -> list[Access[T]]:
    rules_of = defaultdict(list)
    for subject, rule in found:
        rules_of[subject].append(rule)
    accesses = []
    for subject, rules in rules_of.items():
        rules.sort(key=lambda rule: (-rule.level, rule.group.name))
        accesses.append(Access(subject, Level(rules[0].level), [rule.group for rule in rules]))
    return accesses
