"""Who changed what, kept in the model that Django has for that."""

import json
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from django import forms
from django.contrib.admin.models import ADDITION, CHANGE, DELETION, LogEntry
from django.contrib.auth.models import Group
from django.contrib.contenttypes.models import ContentType
from django.core.paginator import Page, Paginator
from django.db.models import Model
from django.http import HttpRequest
from django.utils.translation import gettext as _
from django.utils.translation import ngettext

from pileus.access.models import Application, Level
from pileus.accounts.models import User
from pileus.http import UserRequest

EVENTS_PER_PAGE = 20


@dataclass(frozen=True)
class Event:
    at: datetime
    title: str
    author: User
    detail: str = ""


def log_creation(request: UserRequest, record: Model) -> None:
    _log(request, record, ADDITION)


def log_deletion(request: UserRequest, record: Model) -> None:
    _log(request, record, DELETION)


def log_change(request: UserRequest, record: Model, what: str) -> None:
    """`what` is marked for translation, but written in English: people read it in their own."""
    _log(request, record, CHANGE, what)


def log_fields(request: UserRequest, record: Model, fields: list[str]) -> None:
    if fields:
        _log(request, record, CHANGE, json.dumps([{"changed": {"fields": fields}}]))


def log_access(request: UserRequest, record: Model, group: Group, level: Level | None) -> None:
    _log(request, record, CHANGE, json.dumps({"group": group.name, "level": level}))


def log_people(request: UserRequest, group: Group, people: list[User], *, added: bool) -> None:
    """On the record of the group, and on the one of each person, as when it is edited."""
    names = [person.username for person in people]
    _log(request, group, CHANGE, json.dumps({"people": names, "added": added}))
    for person in people:
        log_fields(request, person, ["groups"])


def log_opening(
    request: UserRequest, group: Group, application: Application, level: Level | None
) -> None:
    """On the record of the group: `log_access` is for the one of the application."""
    _log(request, group, CHANGE, json.dumps({"application": application.name, "level": level}))


def _log(request: UserRequest, record: Model, action: int, message: str = "") -> None:
    LogEntry.objects.log_actions(request.user.pk, [record], action, message)


def history(request: HttpRequest, record: Model, form: type[forms.ModelForm[Any]]) -> Page[Event]:
    """The latest events first. The form has the names of the fields."""
    entries = LogEntry.objects.filter(
        content_type=ContentType.objects.get_for_model(record), object_id=str(record.pk)
    )
    pages = Paginator(entries.select_related("user").order_by("-pk"), EVENTS_PER_PAGE)
    page: Any = pages.get_page(request.GET.get("events"))
    page.object_list = [_event(entry, form) for entry in page.object_list]
    return page  # type: ignore[no-any-return]


def _event(entry: LogEntry, form: type[forms.ModelForm[Any]]) -> Event:
    title, detail = _describe(entry, form)
    return Event(entry.action_time, title, entry.user, detail)


def _describe(entry: LogEntry, form: type[forms.ModelForm[Any]]) -> tuple[str, str]:
    if entry.action_flag == ADDITION:
        return _("Created"), ""
    try:
        change = json.loads(entry.change_message)
    except ValueError:
        return _(entry.change_message), ""
    match change:
        case {"group": group, "level": None}:
            return _("Access removed from %(group)s") % {"group": group}, ""
        case {"group": group, "level": level}:
            return _("Access given to %(group)s") % {"group": group}, str(Level(level).label)
        case {"application": application, "level": None}:
            return _("Access to %(application)s removed") % {"application": application}, ""
        case {"application": application, "level": level}:
            title = _("Access to %(application)s given") % {"application": application}
            return title, str(Level(level).label)
        case {"people": people, "added": True}:
            title = ngettext("%(count)d person added", "%(count)d people added", len(people))
            return title % {"count": len(people)}, ", ".join(people)
        case {"people": people}:
            title = ngettext("%(count)d person removed", "%(count)d people removed", len(people))
            return title % {"count": len(people)}, ", ".join(people)
        case [{"changed": {"fields": fields, **others}}] if not others:
            known = form.base_fields
            labels = [str(known[name].label) if name in known else _(name) for name in fields]
            return _("Changed: %(fields)s") % {"fields": ", ".join(labels)}, ""
    # Written by the administration of Django, which came before.
    return entry.get_change_message(), ""
