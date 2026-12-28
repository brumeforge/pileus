import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError

from pileus.accounts.models import User

pytestmark = pytest.mark.django_db


@pytest.fixture
def alice() -> User:
    return User.objects.create_user("alice")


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


def test_subjects_are_unique(alice: User) -> None:
    assert alice.subject != User.objects.create_user("bob").subject
