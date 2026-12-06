import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setitem(activities, "Test Activity", {
        "description": "Test",
        "schedule": "Friday",
        "max_participants": 3,
        "participants": ["first+tag@example.com", "second@example.com"],
    })
    with TestClient(app) as client:
        yield client


def test_unregister_removes_only_the_requested_participant(client):
    response = client.delete(
        "/activities/Test%20Activity/signup",
        params={"email": "first+tag@example.com"},
    )

    assert response.status_code == 200
    assert client.get("/activities").json()["Test Activity"]["participants"] == [
        "second@example.com"
    ]


def test_unregister_missing_participant_leaves_activity_unchanged(client):
    response = client.delete(
        "/activities/Test%20Activity/signup", params={"email": "missing@example.com"}
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Student is not signed up for this activity"
    assert client.get("/activities").json()["Test Activity"]["participants"] == [
        "first+tag@example.com", "second@example.com"
    ]


def test_unregister_unknown_activity(client):
    response = client.delete(
        "/activities/Unknown/signup", params={"email": "first+tag@example.com"}
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"
