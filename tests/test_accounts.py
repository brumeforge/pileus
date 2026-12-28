from typing import Any

import pytest
from django.contrib.auth.models import Group
from django.core import mail as outbox
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models.signals import pre_save
from django.test import Client

from pileus.accounts.models import User
from tests.conftest import PASSWORD, confirm, reset_path

pytestmark = pytest.mark.django_db


@pytest.fixture
def alice() -> User:
    return User.objects.create_user("alice", "alice@example.com", PASSWORD)


def rename_with_save(user: User) -> None:
    user.username = "bob"
    user.save()


def rename_with_update(user: User) -> None:
    User.objects.filter(pk=user.pk).update(username="bob")


def rename_with_an_existing_key(user: User) -> None:
    User(pk=user.pk, username="bob", password="!").save()


@pytest.mark.parametrize(
    "rename", [rename_with_save, rename_with_update, rename_with_an_existing_key]
)
def test_a_username_cannot_be_changed(alice: User, rename) -> None:  # type: ignore[no-untyped-def]
    with pytest.raises(IntegrityError, match="cannot be changed"):
        rename(alice)


def test_a_form_explains_that_a_username_cannot_be_changed(alice: User) -> None:
    alice.username = "bob"
    with pytest.raises(ValidationError) as error:
        alice.full_clean(exclude=["password"])
    assert error.value.message_dict == {"username": ["A username cannot be changed."]}


def test_other_details_can_be_changed(alice: User) -> None:
    subject = alice.subject
    alice.first_name = "Alice"
    alice.full_clean(exclude=["password"])
    alice.save()
    alice = User.objects.get(username="alice")
    assert (alice.first_name, alice.subject) == ("Alice", subject)


def delete_one(user: User) -> None:
    user.delete()


def delete_many(user: User) -> None:
    User.objects.filter(pk=user.pk).delete()


def delete_without_its_username(user: User) -> None:
    User.objects.defer("username").get(pk=user.pk).delete()


@pytest.mark.parametrize("delete", [delete_one, delete_many, delete_without_its_username])
def test_the_username_of_a_deleted_account_cannot_be_reused(alice: User, delete) -> None:  # type: ignore[no-untyped-def]
    delete(alice)
    with pytest.raises(IntegrityError, match="deleted account"):
        User.objects.bulk_create([User(username="alice")])


def test_a_form_explains_that_a_username_is_not_available(alice: User) -> None:
    alice.delete()
    with pytest.raises(ValidationError) as error:
        User(username="alice", password="!").full_clean()
    assert error.value.message_dict == {"username": ["This username is not available."]}


def test_usernames_that_differ_only_by_case_are_the_same(alice: User) -> None:
    with pytest.raises(IntegrityError):
        User.objects.create(username="ALICE")


def test_a_username_is_stored_in_lowercase() -> None:
    assert User.objects.create(username="Alice").username == "alice"


def test_the_database_refuses_uppercase_usernames() -> None:
    with pytest.raises(IntegrityError, match="username_in_lowercase"):
        User.objects.bulk_create([User(username="Alice")])


@pytest.mark.parametrize(
    "username", ["alice@example.com", "al ice", "élise", "-alice", "", "a\n", "a" * 33]
)
def test_an_invalid_username_is_refused(username: str) -> None:
    with pytest.raises(ValidationError):
        User.objects.create(username=username)


def test_an_invalid_username_is_explained_once() -> None:
    with pytest.raises(ValidationError) as error:
        User(username="al ice", password="!").full_clean()
    assert list(error.value.message_dict) == ["username"]


def test_the_longest_username_is_accepted() -> None:
    assert User.objects.create(username="a" * 32).pk


def disable_with_save(user: User) -> None:
    user.is_active = False
    user.save()


def disable_with_update(user: User) -> None:
    User.objects.filter(pk=user.pk).update(is_active=False)


def demote(user: User) -> None:
    User.objects.filter(pk=user.pk).update(is_superuser=False)


@pytest.mark.parametrize(
    "remove", [disable_with_save, disable_with_update, demote, delete_one, delete_many]
)
def test_an_administrator_is_always_left(alice: User, remove) -> None:  # type: ignore[no-untyped-def]
    User.objects.update(is_superuser=True)
    alice.refresh_from_db()
    # Neither of them can administrate.
    User.objects.create_superuser("closed", is_active=False)
    User.objects.create_user("carol")
    with pytest.raises(IntegrityError, match="last active administrator"), transaction.atomic():
        remove(alice)
    assert User.objects.get(username="alice").is_active

    User.objects.create_superuser("bob")
    remove(alice)
    assert not User.objects.filter(username="alice", is_active=True, is_superuser=True).exists()


def test_all_the_administrators_do_not_leave_together(alice: User) -> None:
    User.objects.update(is_superuser=True)
    User.objects.create_superuser("bob")
    for remove in (User.objects.all().delete, lambda: User.objects.update(is_active=False)):
        with pytest.raises(IntegrityError, match="last active"), transaction.atomic():
            remove()


def test_a_person_does_not_undo_what_an_administrator_just_did(alice: User) -> None:
    """Both read the account, then each writes it."""

    def close(**kwargs: Any) -> None:
        User.objects.update(is_active=False)

    new = {"password1": "seven red umbrellas dancing", "password2": "seven red umbrellas dancing"}
    for path, form in (
        ("/preferences/", {"language": "", "theme": "dark"}),
        ("/accounts/password/change/", {"oldpassword": PASSWORD} | new),
    ):
        User.objects.update(is_active=True)
        client = Client()
        confirm(client, alice)
        pre_save.connect(close, sender=User)
        try:
            client.post(path, form)
        finally:
            pre_save.disconnect(close, sender=User)
        alice.refresh_from_db()
        assert not alice.is_active
    assert alice.theme == "dark"
    assert alice.check_password(new["password1"])


def test_a_former_email_no_longer_signs_in(alice: User) -> None:
    # allauth notes the address then.
    Client().get(reset_path(alice))
    alice.email = "alice@new.example.com"
    alice.save()
    for login, works in (("alice@example.com", False), ("alice@new.example.com", True)):
        client = Client()
        client.post("/accounts/login/", {"login": login, "password": PASSWORD})
        assert (client.get("/").status_code == 200) is works
    Client().post("/accounts/password/reset/", {"email": "alice@example.com"})
    assert outbox.outbox == [] or outbox.outbox[-1].to != ["alice@example.com"]


@pytest.mark.parametrize("name", ["", "Family", "film lovers", "family,admins", "été"])
def test_the_name_of_a_group_is_plain(name: str) -> None:
    """Applications receive the groups in one line: a comma would add another one."""
    group = Group.objects.create(name="family-2")
    for write in (
        lambda: Group.objects.bulk_create([Group(name=name)]),
        lambda: Group.objects.filter(pk=group.pk).update(name=name),
    ):
        with pytest.raises(IntegrityError, match="only has lowercase"), transaction.atomic():
            write()


def test_subjects_are_unique(alice: User) -> None:
    assert alice.subject != User.objects.create_user("bob").subject
