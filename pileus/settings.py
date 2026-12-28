from urllib.parse import urlsplit

from pileus import config
from pileus.logs import LOGGING as LOGGING

CONFIG = config.load()

SECRET_KEY = CONFIG.secret_key

ALLOWED_HOSTS = [urlsplit(CONFIG.url).hostname]
CSRF_TRUSTED_ORIGINS = [CONFIG.url]

# The "__Host-" prefix makes browsers keep these cookies to the portal's own host: a protected
# application, even a compromised one, never receives them.
SESSION_COOKIE_NAME = "__Host-pileus-session"
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_NAME = "__Host-pileus-csrf"
CSRF_COOKIE_SECURE = True
CSRF_COOKIE_HTTPONLY = True

INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "pileus.accounts",
    "allauth",
    "allauth.account",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "allauth.account.middleware.AccountMiddleware",
]

ROOT_URLCONF = "pileus.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": CONFIG.data_dir / "pileus.sqlite3",
        "OPTIONS": {
            # Take the write lock at once: upgrading a read transaction fails without waiting.
            "transaction_mode": "IMMEDIATE",
            "init_command": "PRAGMA journal_mode=WAL; PRAGMA synchronous=NORMAL;",
        },
    }
}
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

AUTH_USER_MODEL = "accounts.User"

USE_TZ = True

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
DEFAULT_FROM_EMAIL = CONFIG.mail_from
