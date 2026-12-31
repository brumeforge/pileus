from datetime import UTC, datetime, timedelta

import pytest
from django.core import mail as outbox
from django.db import IntegrityError, connection, transaction
from django.test import Client
from django.test.utils import CaptureQueriesContext
from django.utils import timezone

from pileus.accounts.models import Refusal, User
from pileus.accounts.watch import Kind, findings
from tests.conftest import PASSWORD, add_app, add_recovery_codes, confirm
from tests.test_sessions import browser, sign_in

pytestmark = pytest.mark.django_db

NOON = datetime(2026, 12, 31, 12, tzinfo=UTC)
YESTERDAY = NOON - timedelta(days=1)

SECOND_STEP = "/accounts/2fa/authenticate/"


@pytest.fixture
def alice() -> User:
    return User.objects.create_user("alice", "alice@example.com", PASSWORD)


def refused(user: User | None, count: int, method: str = "password", at: datetime = NOON) -> None:
    Refusal.objects.create(
        day=at.date(), user=user, method=method, count=count, last_at=at, last_address="::1"
    )


def came_in(user: User, at: datetime = NOON) -> None:
    user.sign_ins.create(at=at, method="password", user_agent="", address="::1")


def kinds() -> list[tuple[Kind, User | None, int]]:
    found = findings(NOON - timedelta(days=30))
    return [(finding.kind, finding.user, finding.count) for finding in found]


def test_refused_passwords_are_counted(alice: User) -> None:
    sign_in(browser(address="203.0.113.7"), "wrong")
    sign_in(browser(address="203.0.113.8"), "wrong", login="Alice@Example.com")
    for name in ("nobody", "nobody@example.com", "someone else"):
        sign_in(browser(address="203.0.113.9"), "wrong", login=name)
    counts = Refusal.objects.order_by("count").values_list("user", "method", "count")
    assert list(counts) == [(alice.pk, "password", 2), (None, "password", 3)]
    assert Refusal.objects.get(user=alice).last_address == "203.0.113.8"


def test_what_was_typed_is_not_kept() -> None:
    sign_in(browser(), "wrong", login="my secret password")
    kept = Refusal.objects.values().get()
    assert "my secret password" not in str(kept)


def test_the_database_does_the_same_work_without_an_account(alice: User) -> None:
    for _ in range(2):
        shapes = []
        for name in ("alice", "nobody"):
            with CaptureQueriesContext(connection) as queries:
                sign_in(browser(), "wrong", login=name)
            shapes.append([query["sql"].split()[0] for query in queries])
        assert shapes[0] == shapes[1]


def test_a_mistake_of_someone_signed_in_is_not_an_attempt(client: Client, alice: User) -> None:
    add_app(alice)
    confirm(client, alice)
    client.post("/accounts/reauthenticate/", {"password": "wrong"})
    client.post("/accounts/2fa/reauthenticate/", {"code": "000000"})
    assert not Refusal.objects.exists()


@pytest.mark.parametrize("query", ["", "?recovery"])
def test_wrong_codes_are_reported_once_to_their_owner(alice: User, query: str) -> None:
    add_app(alice)
    add_recovery_codes(alice)
    client = browser()
    sign_in(client)
    outbox.outbox.clear()
    for expected in (0, 0, 1, 1):
        client.post(SECOND_STEP + query, {"code": "00000000" if query else "000000"})
        assert len(outbox.outbox) == expected
    assert outbox.outbox[0].subject == "Several wrong codes on your Pileus account"
    assert "They know your password" in outbox.outbox[0].body
    assert Refusal.objects.get().count == 4


def test_a_day_has_one_count_for_each_account(alice: User) -> None:
    for user in (alice, None):
        refused(user, 1)
        refused(user, 1, "code")
        refused(user, 1, at=YESTERDAY)
    for user in (alice, None):
        with pytest.raises(IntegrityError), transaction.atomic():
            refused(user, 1)


def test_old_refusals_are_forgotten(alice: User) -> None:
    now = timezone.now()
    refused(alice, 1, at=now - timedelta(days=91))
    refused(None, 1, at=now - timedelta(days=89))
    sign_in(browser())
    assert Refusal.objects.get().user is None


def test_ordinary_days_say_nothing(alice: User) -> None:
    refused(alice, 9)
    refused(None, 99)
    refused(alice, 2, "code")
    for minutes in range(9):
        came_in(alice, NOON + timedelta(minutes=minutes))
    assert kinds() == []


def attempts(user: User, count: int) -> None:
    Refusal.objects.create(
        day=timezone.localdate(),
        user=user,
        method="password",
        count=count,
        last_at=timezone.now(),
        last_address="::1",
    )


def test_a_password_that_may_have_been_guessed(alice: User) -> None:
    attempts(User.objects.create_user("bob"), 50)
    sign_in(browser())
    attempts(alice, 9)
    sign_in(browser())
    assert kinds() == []
    sign_in(browser(), "wrong")
    # They came in before the tenth refusal, not after it.
    assert kinds() == []
    for _ in range(2):
        sign_in(browser())
    # What is refused later changes nothing.
    sign_in(browser(), "wrong")
    assert kinds() == [(Kind.GUESSED, alice, 10)]


def test_the_attempts_of_the_day_before_are_forgotten(alice: User) -> None:
    refused(alice, 50, at=timezone.now() - timedelta(days=1))
    sign_in(browser())
    assert kinds() == []


def test_a_passkey_is_never_guessed(alice: User) -> None:
    alice.sign_ins.create(at=NOON, method="webauthn", address="::1", refused_before=50)
    assert kinds() == []


def test_wrong_codes_after_the_right_password(alice: User) -> None:
    refused(alice, 3, "code")
    assert kinds() == [(Kind.REFUSED_CODES, alice, 3)]


def test_attempts_on_many_accounts() -> None:
    refused(None, 100, at=YESTERDAY)
    assert kinds() == [(Kind.MANY_TARGETS, None, 100)]
    for number in range(10):
        assert len(kinds()) == 1
        refused(User.objects.create_user(f"user{number}"), 1)
    assert kinds() == [(Kind.MANY_TARGETS, None, 10), (Kind.MANY_TARGETS, None, 100)]


@pytest.mark.parametrize(("minutes", "expected"), [(6, 1), (7, 0)])
def test_many_sign_ins_in_an_hour(alice: User, minutes: int, expected: int) -> None:
    for number in range(12 if expected else 10):
        came_in(alice, NOON - timedelta(minutes=minutes * number))
    assert kinds() == [(Kind.MANY_SIGN_INS, alice, 12)] * expected


def test_the_past_is_left_alone(alice: User) -> None:
    refused(alice, 3, "code", at=NOON - timedelta(days=31))
    assert kinds() == []
