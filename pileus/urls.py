from django.urls import URLPattern, URLResolver, path

from pileus import views
from pileus.accounts.views import preferences, set_language

urlpatterns: list[URLPattern | URLResolver] = [
    path("healthz", views.health, name="health"),
    path("accent.css", views.accent, name="accent"),
    path("icon.svg", views.icon, name="icon"),
    path("logo", views.logo, name="logo"),
    path("language/", set_language, name="set_language"),
    path("preferences/", preferences, name="preferences"),
]

handler400 = "pileus.views.bad_request"
handler403 = "pileus.views.permission_denied"
handler404 = "pileus.views.not_found"
handler500 = "pileus.views.server_error"
