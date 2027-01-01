"""The page of a group, where its people and its applications are chosen."""

import re

import pytest
from django.contrib.auth.models import Group
from django.test import Client

from pileus.access.models import Application, Level
from pileus.accounts.models import User
from tests.conftest import add_passkey, confirm

pytestmark = pytest.mark.django_db


@pytest.fixture
def root(client: Client) -> User:
    user = User.objects.create_superuser("root")
    add_passkey(user)
    confirm(client, user)
    return user


@pytest.fixture
def family(root: User) -> Group:
    return Group.objects.create(name="family")


def page_of(group: Group) -> str:
    return f"/administration/groups/{group.pk}/"


def titles(client: Client, path: str) -> list[str]:
    history = client.get(path).text.partition('<h2 id="history">')[2]
    return re.findall(r"<p><strong>([^<]*)</strong></p>\s*(?:<p>[^<]*</p>)?", history)


def add_application(name: str) -> Application:
    return Application.objects.create(name=name, domain=f"{name.lower()}.example.com")


def test_several_people_are_added_at_once(client: Client, family: Group) -> None:
    a, b, member, closed = (User.objects.create_user(name) for name in ("a", "b", "member", "gone"))
    member.groups.add(family)
    User.objects.filter(pk=closed.pk).update(is_active=False)
    path = f"{page_of(family)}people/"
    shown = re.findall(r'name="id" value="(\d+)"', client.get(path).text)
    assert shown == [str(user.pk) for user in (a, b, User.objects.get(username="root"))]
    # What the page does not offer is ignored.
    answer = client.post(path, {"id": [a.pk, b.pk, closed.pk, 999, "x"]}, follow=True)
    assert "2 people added to the group." in answer.text
    assert set(family.user_set.all()) == {a, b, member}
    assert titles(client, page_of(family)) == ["2 people added"]
    assert titles(client, f"/administration/people/{a.pk}/") == ["Changed: Groups"]
    assert titles(client, f"/administration/people/{member.pk}/") == []


def test_choosing_nobody_adds_nobody(client: Client, family: Group) -> None:
    answer = client.post(f"{page_of(family)}people/?q=root", follow=True)
    assert "Choose at least one person." in answer.text
    assert answer.redirect_chain == [(f"{page_of(family)}people/?q=root", 302)]
    assert not family.user_set.exists()


def test_the_people_to_add_are_searched(client: Client, family: Group) -> None:
    for number in range(10):
        User.objects.create_user(f"user{number}")
    path = f"{page_of(family)}people/"
    assert client.get(f"{path}?q=user3").text.count('name="id"') == 1
    assert "Nobody matches" in client.get(f"{path}?q=nobody").text
    family.user_set.set(User.objects.all())
    assert "Everyone is already in this group" in client.get(path).text


def test_removing_someone_says_what_closes(client: Client, family: Group) -> None:
    friends = Group.objects.create(name="friends")
    films, photos = add_application("Films"), add_application("Photos")
    for application, group in ((films, family), (photos, family), (photos, friends)):
        application.rules.create(group=group, level=Level.SIMPLE)
    alice = User.objects.create_user("alice")
    alice.groups.add(family, friends)
    path = f"{page_of(family)}people/{alice.pk}/remove/"
    assert f'href="{path}"' in client.get(page_of(family)).text
    assert "They can no longer open: Films." in client.get(path).text
    assert family in alice.groups.all()
    assert "alice is no longer in the group." in client.post(path, follow=True).text
    assert alice.groups.get() == friends
    assert titles(client, page_of(family)) == ["1 person removed"]
    assert titles(client, f"/administration/people/{alice.pk}/") == ["Changed: Groups"]
    assert client.get(path).status_code == client.post(path).status_code == 404
    other = f"{page_of(friends)}people/{alice.pk}/remove/"
    films.rules.create(group=Group.objects.create(name="all"), level=Level.SIMPLE)
    photos.rules.filter(group=friends).delete()
    assert "They can still open the same applications." in client.get(other).text


def test_the_applications_of_a_group_are_chosen(client: Client, family: Group) -> None:
    films, photos, music = (add_application(name) for name in ("Films", "Photos", "Music"))
    films.rules.create(group=family, level=Level.SIMPLE)
    music.rules.create(group=family, level=Level.SIMPLE)
    path = f"{page_of(family)}applications/"
    form = {f"application_{films.pk}": 0, f"application_{photos.pk}": 2}
    # Added by someone else in the meantime: its access is not guessed, and nothing is saved.
    refused = client.post(path, form).text
    assert "Choose what the group can do with this application." in refused
    assert "Your changes were not saved" in refused
    assert films.rules.exists()
    for level in (3, "x", ""):
        client.post(path, form | {f"application_{music.pk}": level})
        assert films.rules.exists()
    client.post(path, form | {f"application_{music.pk}": 1})
    found = dict(family.rule_set.values_list("application__name", "level"))
    assert found == {"Photos": Level.STRONG, "Music": Level.SIMPLE}
    expected = ["Access to Photos given", "Access to Films removed"]
    assert titles(client, page_of(family)) == expected
    record = f"/administration/applications/{films.pk}/"
    assert titles(client, record) == ["Access removed from family"]


def test_an_empty_group_says_where_to_start(client: Client, family: Group) -> None:
    page = client.get(page_of(family)).text
    assert f'href="{page_of(family)}people/"' in page
    assert "The portal has no application yet." in page
    films = add_application("Films")
    assert f'href="{page_of(family)}applications/"' in client.get(page_of(family)).text
    films.rules.create(group=family, level=Level.SIMPLE)
    record = client.get(f"/administration/applications/{films.pk}/").text
    assert f'href="{page_of(family)}people/"' in record
