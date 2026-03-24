import copy
import pytest
from fastapi.testclient import TestClient

from src.app import app, activities

# Store original activities for reset
original_activities = copy.deepcopy(activities)


@pytest.fixture(autouse=True)
def reset_activities():
    """Reset activities to original state before each test."""
    global activities
    activities.clear()
    activities.update(copy.deepcopy(original_activities))


client = TestClient(app)


def test_get_activities():
    """Test GET /activities returns all activities with correct structure."""
    # Arrange - activities are reset to original state

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, dict)
    assert "Chess Club" in data
    assert "description" in data["Chess Club"]
    assert "schedule" in data["Chess Club"]
    assert "max_participants" in data["Chess Club"]
    assert "participants" in data["Chess Club"]
    assert len(data["Chess Club"]["participants"]) == 2


def test_signup_success():
    """Test successful signup for an activity."""
    # Arrange
    email = "newstudent@mergington.edu"
    activity_name = "Chess Club"

    # Act
    response = client.post(f"/activities/{activity_name}/signup?email={email}")

    # Assert
    assert response.status_code == 200
    result = response.json()
    assert "message" in result
    assert f"Signed up {email} for {activity_name}" == result["message"]

    # Verify participant was added
    get_response = client.get("/activities")
    data = get_response.json()
    assert email in data[activity_name]["participants"]


def test_signup_duplicate():
    """Test signup fails when student is already signed up."""
    # Arrange
    email = "michael@mergington.edu"  # Already in Chess Club
    activity_name = "Chess Club"

    # Act
    response = client.post(f"/activities/{activity_name}/signup?email={email}")

    # Assert
    assert response.status_code == 400
    result = response.json()
    assert "detail" in result
    assert "Student is already signed up for this activity" == result["detail"]


def test_signup_invalid_activity():
    """Test signup fails for non-existent activity."""
    # Arrange
    email = "test@mergington.edu"
    activity_name = "NonExistentActivity"

    # Act
    response = client.post(f"/activities/{activity_name}/signup?email={email}")

    # Assert
    assert response.status_code == 404
    result = response.json()
    assert "detail" in result
    assert "Activity not found" == result["detail"]


def test_unregister_success():
    """Test successful unregister from an activity."""
    # Arrange
    email = "testuser@mergington.edu"
    activity_name = "Chess Club"
    # First sign up
    client.post(f"/activities/{activity_name}/signup?email={email}")

    # Act
    response = client.delete(f"/activities/{activity_name}/signup?email={email}")

    # Assert
    assert response.status_code == 200
    result = response.json()
    assert "message" in result
    assert f"Unregistered {email} from {activity_name}" == result["message"]

    # Verify participant was removed
    get_response = client.get("/activities")
    data = get_response.json()
    assert email not in data[activity_name]["participants"]


def test_unregister_not_signed_up():
    """Test unregister fails when student is not signed up."""
    # Arrange
    email = "notsigned@mergington.edu"
    activity_name = "Chess Club"

    # Act
    response = client.delete(f"/activities/{activity_name}/signup?email={email}")

    # Assert
    assert response.status_code == 400
    result = response.json()
    assert "detail" in result
    assert "Student not signed up" == result["detail"]


def test_unregister_invalid_activity():
    """Test unregister fails for non-existent activity."""
    # Arrange
    email = "test@mergington.edu"
    activity_name = "NonExistentActivity"

    # Act
    response = client.delete(f"/activities/{activity_name}/signup?email={email}")

    # Assert
    assert response.status_code == 404
    result = response.json()
    assert "detail" in result
    assert "Activity not found" == result["detail"]