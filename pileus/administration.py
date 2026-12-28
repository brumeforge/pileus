"""The administration of Django, until Pileus has its own."""

from functools import wraps
from typing import Any

from allauth.mfa.models import Authenticator
from allauth.usersessions.models import UserSession
from django import forms
from django.contrib import admin, messages
from django.contrib.auth.decorators import login_not_required
from django.contrib.auth.models import Group
from django.core.exceptions import PermissionDenied
from django.db.models import QuerySet
from django.http import HttpRequest, HttpResponse, HttpResponseBase
from django.shortcuts import redirect
from django.urls import reverse
from django.utils.decorators import method_decorator
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy

from pileus.access.models import Application, Rule, validate_group_name
from pileus.accounts.alerts import tell_factors_removed
from pileus.accounts.factors import has_second_factor
from pileus.accounts.models import User
from pileus.accounts.security import recent_proof_required


class Administration(admin.AdminSite):
    site_title = site_header = index_title = gettext_lazy("Administration")

    def has_permission(self, request: HttpRequest) -> bool:
        return request.user.is_active and bool(getattr(request.user, "is_superuser", False))

    def admin_view(self, view: Any, cacheable: bool = False) -> Any:
        """Only for administrators, with two factors and a recent proof."""
        with_recent_proof = recent_proof_required(super().admin_view(view, cacheable))

        @wraps(view)
        def wrapper(request: Any, *args: Any, **kwargs: Any) -> HttpResponseBase:
            if not self.has_permission(request):
                raise PermissionDenied
            if not has_second_factor(request.user):
                messages.warning(
                    request,
                    _(
                        "Administration needs two factors: first add a passkey or an "
                        "authenticator app."
                    ),
                )
                return redirect("security")
            return with_recent_proof(request, *args, **kwargs)

        return wrapper

    # Those of Django know nothing of second factors, limits and alerts.
    @method_decorator(login_not_required)
    def login(self, request: HttpRequest, extra_context: Any = None) -> HttpResponse:
        return redirect(f"{reverse('account_login')}?{request.GET.urlencode()}")

    def password_change(self, request: HttpRequest, extra_context: Any = None) -> Any:
        return redirect("account_change_password")


site = Administration()
# It would delete the last administrator, or a whole list by mistake.
site.disable_action("delete_selected")


class UserForm(forms.ModelForm):  # type: ignore[type-arg]
    class Meta:
        model = User
        fields = (
            "username",
            "first_name",
            "last_name",
            "email",
            "is_active",
            "is_superuser",
            "groups",
        )
        labels = {"is_superuser": gettext_lazy("Administrator")}  # noqa: RUF012
        help_texts = {  # noqa: RUF012
            "username": gettext_lazy(
                "Final, and never given to someone else: applications name their accounts after it."
            ),
            "email": gettext_lazy(
                "The person chooses their password with “Forgot your password?” on the sign-in "
                "page. Without an email, they cannot."
            ),
            "is_active": gettext_lazy(
                "Untick it to close the account and its sessions at once, without deleting it."
            ),
            "is_superuser": gettext_lazy("Can open this administration."),
        }


@admin.register(User, site=site)
class UserAdmin(admin.ModelAdmin):  # type: ignore[type-arg]
    form = UserForm
    list_display = ("username", "first_name", "last_name", "email", "is_active", "is_superuser")
    list_filter = ("is_active", "is_superuser", "groups")
    search_fields = ("username", "first_name", "last_name", "email")
    ordering = ("username",)
    filter_horizontal = ("groups",)
    actions = ("remove_factors",)

    # Nobody closes their own account by mistake, so an administrator always remains.
    def get_readonly_fields(self, request: HttpRequest, obj: User | None = None) -> tuple[str, ...]:
        if obj is None:
            return ()
        own = ("is_active", "is_superuser") if obj == request.user else ()
        return ("username", *own)

    def has_delete_permission(self, request: HttpRequest, obj: User | None = None) -> bool:
        return obj != request.user

    def delete_view(self, request: HttpRequest, *args: Any, **kwargs: Any) -> Any:
        if request.method == "GET":
            text = _(
                "Deleting is final: this username can never be used again. To close the account, "
                "untick “Active” instead."
            )
            self.message_user(request, text, messages.WARNING)
        return super().delete_view(request, *args, **kwargs)

    def save_model(self, request: HttpRequest, obj: User, form: Any, change: bool) -> None:
        if not change:
            obj.set_unusable_password()
        super().save_model(request, obj, form, change)

    @admin.action(
        description=gettext_lazy(
            "Remove all passkeys, authenticator app and recovery codes (if lost)"
        )
    )
    def remove_factors(self, request: HttpRequest, users: QuerySet[User]) -> None:
        # One by one, as it opens the account to whoever knows the password.
        user = users.first() if users.count() == 1 else None
        if user is None or user == request.user:
            self.message_user(request, _("Choose one account, not yours."), messages.ERROR)
            return
        Authenticator.objects.filter(user=user).delete()
        # They may be in the hands of whoever has the lost device.
        for session in UserSession.objects.filter(user=user):
            session.end()
        tell_factors_removed(request, user)
        self.log_change(request, user, "Second factors removed.")
        text = _("The second factors of %(username)s are removed, and their devices signed out.")
        self.message_user(request, text % {"username": user.username}, messages.SUCCESS)


class GroupForm(forms.ModelForm):  # type: ignore[type-arg]
    class Meta:
        model = Group
        fields = ("name",)

    def clean_name(self) -> str:
        name: str = self.cleaned_data["name"]
        validate_group_name(name)
        return name


@admin.register(Group, site=site)
class GroupAdmin(admin.ModelAdmin):  # type: ignore[type-arg]
    form = GroupForm
    search_fields = ("name",)
    ordering = ("name",)


class RuleInline(admin.TabularInline):  # type: ignore[type-arg]
    model = Rule
    extra = 1
    verbose_name_plural = gettext_lazy("access rules (without one, nobody gets in)")


@admin.register(Application, site=site)
class ApplicationAdmin(admin.ModelAdmin):  # type: ignore[type-arg]
    list_display = ("name", "domain", "admitted_groups", "opened_paths")
    search_fields = ("name", "domain")
    inlines = (RuleInline,)

    def get_queryset(self, request: HttpRequest) -> QuerySet[Application]:
        return super().get_queryset(request).prefetch_related("rules__group")

    @admin.display(description=gettext_lazy("admitted groups"))
    def admitted_groups(self, application: Application) -> str:
        return ", ".join(sorted(rule.group.name for rule in application.rules.all())) or _("nobody")

    @admin.display(description=gettext_lazy("open without signing in"))
    def opened_paths(self, application: Application) -> str:
        return ", ".join(application.open_paths.split())
