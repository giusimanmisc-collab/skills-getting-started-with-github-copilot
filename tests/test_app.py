from fastapi.testclient import TestClient


def test_get_activities_returns_available_activities(client: TestClient) -> None:
    response = client.get("/activities")

    assert response.status_code == 200
    activities = response.json()
    assert "Soccer Club" in activities
    assert {
        "description",
        "schedule",
        "max_participants",
        "participants",
    } <= activities["Soccer Club"].keys()


def test_signup_adds_participant(client: TestClient) -> None:
    email = "student@example.com"

    response = client.post(
        "/activities/Soccer Club/signup",
        params={"email": email},
    )

    assert response.status_code == 200
    assert response.json() == {"message": f"Signed up {email} for Soccer Club"}
    assert email in client.get("/activities").json()["Soccer Club"]["participants"]


def test_signup_returns_404_for_unknown_activity(client: TestClient) -> None:
    response = client.post(
        "/activities/Unknown/signup",
        params={"email": "student@example.com"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_signup_rejects_duplicate_participant(client: TestClient) -> None:
    email = "student@example.com"
    client.post("/activities/Soccer Club/signup", params={"email": email})

    response = client.post(
        "/activities/Soccer Club/signup",
        params={"email": email},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Student already signed up for this activity"


def test_unregister_removes_participant(client: TestClient) -> None:
    email = "student@example.com"
    client.post("/activities/Soccer Club/signup", params={"email": email})

    response = client.delete(
        "/activities/Soccer Club/signup",
        params={"email": email},
    )

    assert response.status_code == 200
    assert response.json() == {"message": f"Unregistered {email} from Soccer Club"}
    assert email not in client.get("/activities").json()["Soccer Club"]["participants"]


def test_unregister_returns_404_for_unknown_activity(client: TestClient) -> None:
    response = client.delete(
        "/activities/Unknown/signup",
        params={"email": "student@example.com"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_returns_404_for_unregistered_participant(
    client: TestClient,
) -> None:
    response = client.delete(
        "/activities/Soccer Club/signup",
        params={"email": "student@example.com"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Student is not signed up for this activity"
