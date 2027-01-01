from collections.abc import Callable

from django.http import HttpResponse
from django.shortcuts import redirect
from django.urls import URLPattern, path

from pileus.administration import (
    applications,
    groups,
    invitations,
    openid,
    people,
    statistics,
    watch,
)
from pileus.administration.pages import administrators_only
from pileus.http import UserRequest


def protected(route: str, view: Callable[..., HttpResponse], name: str) -> URLPattern:
    """Here rather than on each view, where one could be forgotten."""
    return path(route, administrators_only(view), name=name)


def home(request: UserRequest) -> HttpResponse:
    return redirect("people")


urlpatterns = [
    protected("", home, "administration"),
    protected("people/", people.people, "people"),
    protected("people/add/", people.add_person, "add_person"),
    protected("people/groups/", people.change_groups, "change_groups"),
    protected("people/close/", people.close_accounts, "close_accounts"),
    protected("people/reopen/", people.reopen_accounts, "reopen_accounts"),
    protected("people/<int:pk>/", people.person, "person"),
    protected("people/<int:pk>/edit/", people.edit_person, "edit_person"),
    protected("people/<int:pk>/remove-factors/", people.remove_factors, "remove_factors"),
    protected("people/<int:pk>/delete/", people.delete_person, "delete_person"),
    protected("watch/", watch.watch, "watch"),
    protected("statistics/", statistics.statistics, "statistics"),
    protected("invitations/", invitations.invitations, "invitations"),
    protected("invitations/add/", invitations.invite, "invite"),
    protected("invitations/renew/", invitations.renew_invitations, "renew_invitations"),
    protected("invitations/cancel/", invitations.cancel_invitations, "cancel_invitations"),
    protected("invitations/<uuid:pk>/", invitations.invitation, "invitation_record"),
    protected("groups/", groups.groups, "groups"),
    protected("groups/add/", groups.add_group, "add_group"),
    protected("groups/<int:pk>/", groups.group, "group"),
    protected("groups/<int:pk>/people/", groups.add_people, "add_people"),
    protected(
        "groups/<int:pk>/people/<int:person_pk>/remove/", groups.remove_person, "remove_person"
    ),
    protected("groups/<int:pk>/applications/", groups.choose_applications, "choose_applications"),
    protected("groups/<int:pk>/rename/", groups.rename_group, "rename_group"),
    protected("groups/<int:pk>/delete/", groups.delete_group, "delete_group"),
    protected("applications/", applications.applications, "applications"),
    protected("applications/add/", applications.add_application, "add_application"),
    protected("applications/<int:pk>/", applications.application, "application"),
    protected("applications/<int:pk>/edit/", applications.edit_application, "edit_application"),
    protected("applications/<int:pk>/logo/", applications.change_logo, "change_logo"),
    protected(
        "applications/<int:pk>/delete/", applications.delete_application, "delete_application"
    ),
    protected("applications/<int:pk>/openid/enable/", openid.enable_openid, "enable_openid"),
    protected("applications/<int:pk>/openid/edit/", openid.edit_openid, "edit_openid"),
    protected("applications/<int:pk>/openid/secret/", openid.replace_secret, "replace_secret"),
    protected("applications/<int:pk>/openid/disable/", openid.disable_openid, "disable_openid"),
]
