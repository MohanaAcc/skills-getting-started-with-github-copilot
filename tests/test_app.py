import pytest
from fastapi.testclient import TestClient

from src.app import activities, app

client = TestClient(app)


@pytest.fixture
def activity_for_test():
    name = "Test Activity"
    activities[name] = {
        "description": "Activity used in endpoint tests",
        "schedule": "Mondays",
        "max_participants": 10,
        "participants": ["student@mergington.edu"],
    }
    yield name
    del activities[name]


def test_unregister_participant_removes_them_from_activity(activity_for_test):
    # Arrange
    activity_name = activity_for_test
    email = "student@mergington.edu"

    # Act
    response = client.delete(
        f"/activities/{activity_name}/participants",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Unregistered {email} from {activity_name}"}
    assert email not in activities[activity_name]["participants"]


def test_unregister_unknown_activity_returns_not_found():
    # Act
    response = client.delete(
        "/activities/Unknown%20Activity/participants",
        params={"email": "student@mergington.edu"},
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_student_not_signed_up_returns_not_found(activity_for_test):
    # Act
    response = client.delete(
        f"/activities/{activity_for_test}/participants",
        params={"email": "other@mergington.edu"},
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Student is not signed up for this activity"
