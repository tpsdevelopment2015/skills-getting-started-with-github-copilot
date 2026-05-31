import copy

import pytest
from fastapi.testclient import TestClient

from src.app import app, activities

initial_activities = copy.deepcopy(activities)


@pytest.fixture(autouse=True)
def restore_activities():
    yield
    activities.clear()
    activities.update(copy.deepcopy(initial_activities))


@pytest.fixture
def client():
    return TestClient(app)


def test_get_activities_returns_current_activities(client):
    response = client.get("/activities")

    assert response.status_code == 200
    data = response.json()
    assert "Chess Club" in data
    assert data["Chess Club"]["description"] == "Learn strategies and compete in chess tournaments"


def test_signup_for_activity_adds_participant(client):
    response = client.post("/activities/Chess%20Club/signup?email=test@mergington.edu")

    assert response.status_code == 200
    assert response.json()["message"] == "Signed up test@mergington.edu for Chess Club"
    assert "test@mergington.edu" in activities["Chess Club"]["participants"]


def test_signup_duplicate_returns_400(client):
    client.post("/activities/Chess%20Club/signup?email=repeat@mergington.edu")
    response = client.post("/activities/Chess%20Club/signup?email=repeat@mergington.edu")

    assert response.status_code == 400
    assert response.json()["detail"] == "Student already signed up for this activity"


def test_remove_participant_unsubscribes_student(client):
    response = client.delete("/activities/Chess%20Club/participants?email=michael@mergington.edu")

    assert response.status_code == 200
    assert response.json()["message"] == "Removed michael@mergington.edu from Chess Club"
    assert "michael@mergington.edu" not in activities["Chess Club"]["participants"]


def test_remove_missing_participant_returns_404(client):
    response = client.delete("/activities/Chess%20Club/participants?email=missing@mergington.edu")

    assert response.status_code == 404
    assert response.json()["detail"] == "Participant not found in this activity"
