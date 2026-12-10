import pytest


def test_list_activities(client):
    response = client.get("/activities")

    assert response.status_code == 200
    chess = response.json()["Chess Club"]
    assert set(chess) == {"description", "schedule", "max_participants", "participants"}
    assert "michael@mergington.edu" in chess["participants"]


def test_signup_adds_participant(client):
    email = "new.student+chess@mergington.edu"

    response = client.post("/activities/Chess Club/signup", params={"email": email})

    assert response.status_code == 200
    assert response.json() == {"message": f"Signed up {email} for Chess Club"}
    assert email in client.get("/activities").json()["Chess Club"]["participants"]


def test_duplicate_signup_does_not_change_participants(client):
    before = client.get("/activities").json()

    response = client.post(
        "/activities/Chess Club/signup", params={"email": "michael@mergington.edu"}
    )

    assert response.status_code == 400
    assert response.json() == {"detail": "Student already signed up for this activity"}
    assert client.get("/activities").json() == before


def test_unregister_removes_participant(client):
    email = "michael@mergington.edu"

    response = client.delete("/activities/Chess Club/signup", params={"email": email})

    assert response.status_code == 200
    assert response.json() == {"message": f"Unregistered {email} from Chess Club"}
    assert email not in client.get("/activities").json()["Chess Club"]["participants"]


def test_unregister_absent_participant_does_not_change_participants(client):
    before = client.get("/activities").json()

    response = client.delete(
        "/activities/Chess Club/signup", params={"email": "absent@mergington.edu"}
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Student is not signed up for this activity"}
    assert client.get("/activities").json() == before


@pytest.mark.parametrize("method", ["POST", "DELETE"])
def test_unknown_activity_does_not_change_participants(client, method):
    before = client.get("/activities").json()

    response = client.request(
        method, "/activities/Unknown Club/signup", params={"email": "student@mergington.edu"}
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Activity not found"}
    assert client.get("/activities").json() == before


@pytest.mark.parametrize("method", ["POST", "DELETE"])
def test_missing_email_does_not_change_participants(client, method):
    before = client.get("/activities").json()

    response = client.request(method, "/activities/Chess Club/signup")

    assert response.status_code == 422
    assert client.get("/activities").json() == before
