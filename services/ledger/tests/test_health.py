import pytest
from django.test import Client


@pytest.mark.django_db
def test_health_is_ok_when_database_is_up(client: Client) -> None:
    response = client.get("/api/v1/health/")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}
