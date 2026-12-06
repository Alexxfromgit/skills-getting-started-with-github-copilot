from copy import deepcopy

import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


@pytest.fixture(autouse=True)
def isolated_activities():
    original_activities = deepcopy(activities)
    yield activities
    activities.clear()
    activities.update(original_activities)


@pytest.fixture
def client(isolated_activities):
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def sample_activity(isolated_activities):
    activity_name = "Test Activity"
    isolated_activities[activity_name] = {
        "description": "Test",
        "schedule": "Friday",
        "max_participants": 3,
        "participants": ["first+tag@example.com", "second@example.com"],
    }
    return activity_name
