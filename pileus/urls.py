from allauth.account import views as allauth_views
from allauth.idp.oidc import views as openid_views
from allauth.mfa.recovery_codes import views as recovery_codes_views
from django.contrib.auth.decorators import login_not_required
from django.urls import URLPattern, URLResolver, include, path, re_path
from django.views.generic import RedirectView

from pileus import views
from pileus.access import openid
from pileus.access.views import application_logo, open_application, opening_failed
from pileus.accounts import security
from pileus.accounts.invitations import accept, welcome
from pileus.accounts.views import account, home, set_language, sign_ins

# Under the names that allauth looks for, and one by one: it also lets devices sign in with a code.
openid_urlpatterns: list[URLPattern | URLResolver] = [
    path(".well-known/openid-configuration", openid_views.configuration, name="configuration"),
    path(".well-known/jwks.json", openid_views.jwks, name="jwks"),
    path("openid/authorize", openid.authorize, name="authorization"),
    path("openid/token", openid.token, name="token"),
    path("openid/userinfo", openid_views.user_info, name="userinfo"),
    path("openid/revoke", openid_views.revoke, name="revoke"),
    path("openid/introspect", openid_views.introspect, name="introspect"),
    # Its discovery needs these addresses to exist, before the adapter removes them.
    path("openid/device", views.missing, name="device_code"),
    path("openid/logout", views.missing, name="logout"),
]

urlpatterns: list[URLPattern | URLResolver] = [
    path("", include(([path("", include((openid_urlpatterns, "oidc")))], "idp"))),
    path("healthz", views.health, name="health"),
    path("accent.css", views.accent, name="accent"),
    path("logo", views.logo, name="logo"),
    path("", home, name="home"),
    path("administration/", include("pileus.administration.urls")),
    path("language/", set_language, name="set_language"),
    path("applications/<int:pk>/logo", application_logo, name="application_logo"),
    path("open/failed/", opening_failed, name="opening_failed"),
    path("open/<str:sealed_opening>/", open_application, name="open_application"),
    path("security/", security.security, name="security"),
    # Where allauth goes once a factor is added or removed.
    path("security/", security.security, name="mfa_index"),
    path("security/sign-ins/", sign_ins, name="sign_ins"),
    path("security/devices/<int:pk>/sign-out/", security.sign_out_device, name="sign_out_device"),
    path(
        "security/devices/sign-out-others/",
        security.sign_out_other_devices,
        name="sign_out_other_devices",
    ),
    path("invitation/<str:token>/", accept, name="invitation"),
    path("welcome/", welcome, name="welcome"),
    path("account/", account, name="account"),
    path(
        ".well-known/change-password",
        RedirectView.as_view(pattern_name="account_change_password"),
    ),
    path(".well-known/passkey-endpoints", security.passkey_endpoints, name="passkey_endpoints"),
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
        login_not_required(RedirectView.as_view(pattern_name="account_login")),
        name="account_reset_password_from_key_done",
    ),
    path("accounts/password/set/", security.SetPassword.as_view(), name="account_set_password"),
    path("accounts/password/remove/", security.remove_password, name="remove_password"),
    path(
        "accounts/reauthenticate/",
        security.ConfirmWithPassword.as_view(),
        name="account_reauthenticate",
    ),
    path("accounts/2fa/authenticate/", security.SecondStep.as_view(), name="mfa_authenticate"),
    path(
        "accounts/2fa/reauthenticate/", security.ConfirmWithApp.as_view(), name="mfa_reauthenticate"
    ),
    path("accounts/app/activate/", security.ActivateApp.as_view(), name="mfa_activate_totp"),
    path("accounts/app/deactivate/", security.DeactivateApp.as_view(), name="mfa_deactivate_totp"),
    path(
        "accounts/recovery-codes/",
        recovery_codes_views.view_recovery_codes,
        name="mfa_view_recovery_codes",
    ),
    path(
        "accounts/recovery-codes/new/",
        security.GenerateRecoveryCodes.as_view(),
        name="mfa_generate_recovery_codes",
    ),
    path("accounts/passkeys/add/", security.AddPasskey.as_view(), name="mfa_add_webauthn"),
    path(
        "accounts/passkeys/login/", security.SignInWithPasskey.as_view(), name="mfa_login_webauthn"
    ),
    path(
        "accounts/passkeys/reauthenticate/",
        security.ConfirmWithPasskey.as_view(),
        name="mfa_reauthenticate_webauthn",
    ),
    path(
        "accounts/passkeys/<int:pk>/rename/",
        security.RenamePasskey.as_view(),
        name="mfa_edit_webauthn",
    ),
    path(
        "accounts/passkeys/<int:pk>/delete/",
        security.RemovePasskey.as_view(),
        name="mfa_remove_webauthn",
    ),
    # The sign-in page of allauth needs the address of this one to exist.
    path("accounts/signup/", views.missing, name="account_signup"),
]

handler400 = "pileus.views.bad_request"
handler403 = "pileus.views.permission_denied"
handler404 = "pileus.views.not_found"
handler500 = "pileus.views.server_error"
