from datetime import timedelta

import pytest
from django.contrib.auth.models import User
from django.core.cache import cache
from django.utils import timezone

from applications import demo


@pytest.fixture(autouse=True)
def fresh_throttle():
    cache.clear()


@pytest.mark.django_db
def test_demo_logs_in_to_an_account_with_sample_data(client):
    response = client.post("/api/auth/demo/")
    assert response.status_code == 201

    client.credentials(HTTP_AUTHORIZATION=f"Bearer {response.json()['access']}")
    assert client.get("/api/auth/me/").json()["username"].startswith("demo-")
    assert len(client.get("/api/applications/").json()) == 12


@pytest.mark.django_db
def test_every_visitor_gets_their_own_account(client):
    client.post("/api/auth/demo/")
    client.post("/api/auth/demo/")
    first, second = demo.guests()
    first.applications.all().delete()
    assert second.applications.count() == 12


@pytest.mark.django_db
def test_old_guests_are_removed_but_real_users_stay(client):
    old = timezone.now() - timedelta(days=2)
    guest = demo.create_guest()
    real = User.objects.create_user(username="demo-real", password="s3cure-pass-123")
    User.objects.filter(pk__in=[guest.pk, real.pk]).update(date_joined=old)

    client.post("/api/auth/demo/")
    assert not User.objects.filter(pk=guest.pk).exists()
    assert User.objects.filter(pk=real.pk).exists()


@pytest.mark.django_db
def test_demo_stops_at_the_guest_limit(client, monkeypatch):
    monkeypatch.setattr(demo, "MAX_GUESTS", 1)
    assert client.post("/api/auth/demo/").status_code == 201
    assert client.post("/api/auth/demo/").status_code == 503


@pytest.mark.django_db
def test_demo_is_rate_limited(client):
    codes = [client.post("/api/auth/demo/").status_code for _ in range(11)]
    assert codes == [201] * 10 + [429]
