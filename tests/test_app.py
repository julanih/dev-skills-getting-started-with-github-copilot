from copy import deepcopy

from fastapi.testclient import TestClient
import pytest

from src.app import app, activities

INITIAL_ACTIVITIES = deepcopy(activities)


@pytest.fixture(autouse=True)
def reset_activities():
    activities.clear()
    activities.update(deepcopy(INITIAL_ACTIVITIES))
    yield


client = TestClient(app)


def test_root_redirects_to_static_index():
    response = client.get("/", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_get_activities_returns_activities():
    response = client.get("/activities")
    assert response.status_code == 200
    assert response.json()["Chess Club"]["max_participants"] == 12


def test_signup_for_activity_success():
    response = client.post(
        "/activities/Swimming Club/signup",
        params={"email": "newstudent@mergington.edu"},
    )
    assert response.status_code == 200
    assert response.json() == {"message": "Signed up newstudent@mergington.edu for Swimming Club"}
    assert "newstudent@mergington.edu" in activities["Swimming Club"]["participants"]


def test_signup_duplicate_returns_400():
    response = client.post(
        "/activities/Chess Club/signup",
        params={"email": "michael@mergington.edu"},
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Student already signed up for this activity"


def test_signup_missing_activity_returns_404():
    response = client.post(
        "/activities/Nonexistent/signup",
        params={"email": "x@x.com"},
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_remove_participant_success():
    response = client.delete(
        "/activities/Gym Class/participants",
        params={"email": "john@mergington.edu"},
    )
    assert response.status_code == 200
    assert response.json() == {"message": "Removed john@mergington.edu from Gym Class"}
    assert "john@mergington.edu" not in activities["Gym Class"]["participants"]


def test_remove_missing_participant_returns_404():
    response = client.delete(
        "/activities/Drama Club/participants",
        params={"email": "missing@mergington.edu"},
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "Participant not found"
