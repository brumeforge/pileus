from django.urls import URLPattern, URLResolver, path

from pileus import views

urlpatterns: list[URLPattern | URLResolver] = [
    path("healthz", views.health, name="health"),
]
