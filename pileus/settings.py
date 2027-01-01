from email.utils import formataddr, parseaddr
from pathlib import Path
from urllib.parse import urlsplit

from django.conf.locale import LANG_INFO
from django.contrib.messages import ERROR
from django.utils.csp import CSP

from pileus import config, languages
from pileus.logs import LOGGING as LOGGING

CONFIG = config.load()
BASE_DIR = Path(__file__).parent

SECRET_KEY = CONFIG.secret_key

PORTAL_URL = CONFIG.url
TRUSTED_PROXIES = CONFIG.trusted_proxies

ALLOWED_HOSTS = [urlsplit(CONFIG.url).hostname]
CSRF_TRUSTED_ORIGINS = [CONFIG.url]

# The "__Host-" prefix makes browsers keep these cookies to the portal's own host: a protected
# application, even a compromised one, never receives them.
SESSION_COOKIE_NAME = "__Host-pileus-session"
SESSION_COOKIE_SECURE = True
SESSION_COOKIE_AGE = CONFIG.session_hours * 3600
CSRF_COOKIE_NAME = "__Host-pileus-csrf"
CSRF_COOKIE_SECURE = True
CSRF_COOKIE_HTTPONLY = True
LANGUAGE_COOKIE_NAME = "__Host-pileus-language"
LANGUAGE_COOKIE_SECURE = True
LANGUAGE_COOKIE_HTTPONLY = True
LANGUAGE_COOKIE_SAMESITE = "Lax"
LANGUAGE_COOKIE_AGE = 365 * 24 * 3600

SECURE_CSP = {
    "default-src": [CSP.NONE],
    "script-src": [CSP.SELF],
    "style-src": [CSP.SELF],
    "font-src": [CSP.SELF],
    # Inline for the QR code, which must not be kept anywhere.
    "img-src": [CSP.SELF, "data:"],
    "connect-src": [CSP.SELF],
    "form-action": [CSP.SELF],
    "frame-ancestors": [CSP.NONE],
    "base-uri": [CSP.NONE],
}
X_FRAME_OPTIONS = "DENY"
SECURE_HSTS_SECONDS = 365 * 24 * 3600
CSRF_FAILURE_VIEW = "pileus.views.csrf_failure"

INSTALLED_APPS = [
    # Only for its model of the history: its pages are not served, nor looked for.
    "django.contrib.admin.apps.SimpleAdminConfig",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.forms",
    "pileus.accounts",
    "pileus.access",
    "allauth",
    "allauth.account",
    "allauth.mfa",
    "allauth.usersessions",
    "allauth.idp.oidc",
]

MIDDLEWARE = [
    "pileus.cookies.PlainCookiesMiddleware",
    "pileus.access.gate.GateMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.csp.ContentSecurityPolicyMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    # A page is private unless it says otherwise.
    "django.contrib.auth.middleware.LoginRequiredMiddleware",
    "pileus.accounts.browsers.BrowserMiddleware",
    "pileus.languages.LanguageMiddleware",
    # After the language, for the page that it shows.
    "pileus.accounts.invitations.InvitationMiddleware",
    # After the language, for the page that refuses a wrong host.
    "django.middleware.common.CommonMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "allauth.account.middleware.AccountMiddleware",
]

ROOT_URLCONF = "pileus.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "pileus.context.portal",
                "pileus.access.destination.destination",
            ],
        },
    },
]

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": CONFIG.data_dir / "pileus.sqlite3",
        # Opening it takes a third of the time of a check for an application.
        "CONN_MAX_AGE": None,
        "OPTIONS": {
            # Take the write lock at once: upgrading a read transaction fails without waiting.
            "transaction_mode": "IMMEDIATE",
            "init_command": "PRAGMA journal_mode=WAL; PRAGMA synchronous=NORMAL;",
        },
    }
}
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

AUTH_USER_MODEL = "accounts.User"
AUTHENTICATION_BACKENDS = ["allauth.account.auth_backends.AuthenticationBackend"]
# The first one makes the passwords. The other is for the secrets of the applications.
PASSWORD_HASHERS = [
    "pileus.accounts.passwords.BoundedArgon2Hasher",
    "pileus.accounts.passwords.RandomSecretHasher",
]
PASSWORD_MIN_LENGTH = 12
AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
        "OPTIONS": {"min_length": PASSWORD_MIN_LENGTH},
    },
    {"NAME": "pileus.accounts.passwords.StrengthValidator"},
]
# The mail and the pages say "1 hour".
PASSWORD_RESET_TIMEOUT = 3600

LOGIN_URL = "account_login"
LOGIN_REDIRECT_URL = "home"

ACCOUNT_ADAPTER = "pileus.accounts.adapter.AccountAdapter"
ACCOUNT_LOGIN_METHODS = {"username", "email"}
ACCOUNT_EMAIL_VERIFICATION = "none"
ACCOUNT_LOGOUT_REDIRECT_URL = "account_login"
# A recent proof of identity before any change to the ways to sign in.
ACCOUNT_REAUTHENTICATION_REQUIRED = True
ACCOUNT_REAUTHENTICATION_TIMEOUT = 600
# With "Stay signed in".
ACCOUNT_SESSION_COOKIE_AGE = CONFIG.remember_days * 24 * 3600
REMEMBER_BY_DEFAULT = CONFIG.remember_by_default
ACCOUNT_FORMS = {
    "login": "pileus.accounts.forms.LoginForm",
    "change_password": "pileus.accounts.forms.ChangePasswordForm",
    "reset_password": "pileus.accounts.forms.ForgottenPasswordForm",
    "reset_password_from_key": "pileus.accounts.forms.NewPasswordForm",
    "user_token": "pileus.accounts.forms.LinkForm",
    "set_password": "pileus.accounts.forms.SetPasswordForm",
    "reauthenticate": "pileus.accounts.forms.ConfirmWithPasswordForm",
}
MFA_ADAPTER = "pileus.accounts.factors.FactorAdapter"
MFA_SUPPORTED_TYPES = ["webauthn", "totp", "recovery_codes"]
MFA_RECOVERY_CODES_SHOW_ONCE = True
# Even when it only follows a password: a stolen key must not be enough to confirm a change.
MFA_WEBAUTHN_USER_VERIFICATION = "required"
# allauth notes the addresses that it did not check, and refuses a second factor to their accounts.
# That is for portals where people sign up by themselves.
MFA_ALLOW_UNVERIFIED_EMAIL = True
MFA_RATE_LIMITS = {"passkey_options": "30/m/ip"}
MFA_FORMS = {
    "add_webauthn": "pileus.accounts.forms.AddPasskeyForm",
    "edit_webauthn": "pileus.accounts.forms.RenamePasskeyForm",
    "login_webauthn": "pileus.accounts.forms.SignInWithPasskeyForm",
    "authenticate_webauthn": "pileus.accounts.forms.SecondStepPasskeyForm",
    "reauthenticate_webauthn": "pileus.accounts.forms.ConfirmWithPasskeyForm",
    "activate_totp": "pileus.accounts.forms.ActivateAppForm",
    "reauthenticate": "pileus.accounts.forms.ConfirmWithAppForm",
}

ACCOUNT_RATE_LIMITS = {
    # Per visitor whatever the account, then per account and visitor: see the adapter.
    "login_failed": "10/m/ip,5/5m/key",
    # From everywhere. High, as reaching it locks the owner out too.
    "login_account": "100/h/key",
    # Mails to one address: enough for its owner, too few to flood them.
    "reset_password": "20/m/ip,5/h/key",
}

IDP_OIDC_ADAPTER = "pileus.access.openid.OpenIDAdapter"
IDP_OIDC_SCOPE_CHOICES = ["openid", "profile", "email", "groups", "offline_access"]
IDP_OIDC_INTROSPECTION_ENABLED = True
# An application that nobody opens for as long asks to sign in again, as the portal does.
IDP_OIDC_REFRESH_TOKEN_EXPIRES_IN = ACCOUNT_SESSION_COOKIE_AGE

# Holds the counters of failed sign-ins. The single process makes it exact; the default limit of
# 300 entries would let an attacker push the counters out.
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        "OPTIONS": {"MAX_ENTRIES": 100_000},
    }
}

USE_TZ = True
TIME_ZONE = CONFIG.time_zone

PORTAL_NAME = CONFIG.name
PORTAL_LOGO = CONFIG.logo
PORTAL_ACCENT = CONFIG.accent
PLACES = CONFIG.places

# What a missing translation falls back to. The installation chooses DEFAULT_LANGUAGE.
LANGUAGE_CODE = "en"
DEFAULT_LANGUAGE = CONFIG.default_language
LANGUAGES = [
    (code, (name := LANG_INFO[code]["name_local"])[0].upper() + name[1:])
    for code in languages.AVAILABLE
]
LOCALE_PATHS = [languages.LOCALE_DIR]

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "collected"
STORAGES = {
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"},
}

# The names that Brume gives to its messages.
MESSAGE_TAGS = {ERROR: "danger"}

FORM_RENDERER = "django.forms.renderers.TemplatesSetting"

MAILERS = {
    "default": {
        "BACKEND": "django.core.mail.backends.smtp.EmailBackend",
        "OPTIONS": {
            "host": CONFIG.smtp_url.host,
            "port": CONFIG.smtp_url.port,
            "username": CONFIG.smtp_url.username,
            "password": CONFIG.smtp_password,
            "use_ssl": CONFIG.smtp_url.implicit_tls,
            "use_tls": not CONFIG.smtp_url.implicit_tls,
            "timeout": 10,
        },
    }
}
_sender_name, _sender_address = parseaddr(CONFIG.mail_from)
DEFAULT_FROM_EMAIL = formataddr((_sender_name or CONFIG.name, _sender_address))
