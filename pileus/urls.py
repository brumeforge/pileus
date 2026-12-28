from allauth.account import views as allauth_views
from django.urls import URLPattern, URLResolver, path, re_path
from django.views.generic import RedirectView

from pileus import views
from pileus.accounts.views import home, preferences, set_language

urlpatterns: list[URLPattern | URLResolver] = [
    path("healthz", views.health, name="health"),
    path("accent.css", views.accent, name="accent"),
    path("icon.svg", views.icon, name="icon"),
    path("logo", views.logo, name="logo"),
    path("", home, name="home"),
    path("language/", set_language, name="set_language"),
    path("preferences/", preferences, name="preferences"),
    path(
        ".well-known/change-password",
        RedirectView.as_view(pattern_name="account_change_password"),
    ),
    # One by one: allauth has others, that would let people sign up or change their email.
    path("accounts/login/", allauth_views.login, name="account_login"),
    path("accounts/logout/", allauth_views.logout, name="account_logout"),
    path("accounts/inactive/", allauth_views.account_inactive, name="account_inactive"),
    path(
        "accounts/password/change/", allauth_views.password_change, name="account_change_password"
    ),
    path("accounts/password/reset/", allauth_views.password_reset, name="account_reset_password"),
    path(
        "accounts/password/reset/done/",
        allauth_views.password_reset_done,
        name="account_reset_password_done",
    ),
    re_path(
        r"^accounts/password/reset/(?P<uidb36>[0-9A-Za-z]+)-(?P<key>.+)/$",
        allauth_views.password_reset_from_key,
        name="account_reset_password_from_key",
    ),
    path(
        "accounts/password/done/",
        RedirectView.as_view(pattern_name="account_login"),
        name="account_reset_password_from_key_done",
    ),
    # The sign-in page of allauth needs the address of this one to exist.
    path("accounts/signup/", views.missing, name="account_signup"),
]

handler400 = "pileus.views.bad_request"
handler403 = "pileus.views.permission_denied"
handler404 = "pileus.views.not_found"
handler500 = "pileus.views.server_error"
