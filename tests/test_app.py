import pytest

from src.app import activities


def test_root_redirects_to_frontend(client):
    response = client.get("/", follow_redirects=False)

    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_frontend_index_is_served(client):
    response = client.get("/static/index.html")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")


def test_get_activities_returns_current_activity_data(client):
    response = client.get("/activities")

    assert response.status_code == 200
    assert response.json() == activities


def test_signup_adds_requested_participant(client, sample_activity):
    response = client.post(
        f"/activities/{sample_activity.replace(' ', '%20')}/signup",
        params={"email": "new+student@example.com"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "message": "Signed up new+student@example.com for Test Activity"
    }
    assert activities[sample_activity]["participants"] == [
        "first+tag@example.com",
        "second@example.com",
        "new+student@example.com",
    ]


def test_signup_duplicate_participant_is_rejected(client, sample_activity):
    original_participants = list(activities[sample_activity]["participants"])

    response = client.post(
        f"/activities/{sample_activity.replace(' ', '%20')}/signup",
        params={"email": "first+tag@example.com"},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Student already signed up for this activity"
    assert activities[sample_activity]["participants"] == original_participants


def test_signup_without_email_is_rejected(client, sample_activity):
    response = client.post(
        f"/activities/{sample_activity.replace(' ', '%20')}/signup"
    )

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["query", "email"]
    assert activities[sample_activity]["participants"] == [
        "first+tag@example.com",
        "second@example.com",
    ]


def test_unregister_removes_only_requested_participant(client, sample_activity):
    response = client.delete(
        f"/activities/{sample_activity.replace(' ', '%20')}/signup",
        params={"email": "first+tag@example.com"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "message": "Unregistered first+tag@example.com from Test Activity"
    }
    assert activities[sample_activity]["participants"] == ["second@example.com"]


def test_unregister_missing_participant_leaves_activity_unchanged(
    client, sample_activity
):
    original_participants = list(activities[sample_activity]["participants"])

    response = client.delete(
        f"/activities/{sample_activity.replace(' ', '%20')}/signup",
        params={"email": "missing@example.com"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Student is not signed up for this activity"
    assert activities[sample_activity]["participants"] == original_participants


def test_unregister_without_email_is_rejected(client, sample_activity):
    response = client.delete(
        f"/activities/{sample_activity.replace(' ', '%20')}/signup"
    )

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["query", "email"]
    assert activities[sample_activity]["participants"] == [
        "first+tag@example.com",
        "second@example.com",
    ]


@pytest.mark.parametrize("method", ["post", "delete"])
def test_unknown_activity_errors_for_both_signup_methods(client, method):
    response = getattr(client, method)(
        "/activities/Unknown/signup", params={"email": "student@example.com"}
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Activity not found"}
