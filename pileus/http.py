from django.http import HttpRequest

from pileus.accounts.models import User


class UserRequest(HttpRequest):
    """A request to a view that requires a signed-in person."""

    user: User
