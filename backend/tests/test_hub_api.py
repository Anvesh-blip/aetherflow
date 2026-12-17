
from fastapi.testclient import TestClient

from backend.app.main import app

client = TestClient(app)


def test_close_and_reopen_hub():
    original_status = next(
        hub["is_open"]
        for hub in client.get("/hubs").json()
        if hub["id"] == "HUB001"
    )

    response = client.patch(
        "/hubs/HUB001",
        json={"is_open": False},
    )

    assert response.status_code == 200
    assert response.json()["hub"]["is_open"] is False

    response = client.patch(
        "/hubs/HUB001",
        json={"is_open": True},
    )

    assert response.status_code == 200
    assert response.json()["hub"]["is_open"] is True

    client.patch(
        "/hubs/HUB001",
        json={"is_open": original_status},
    )

def test_update_hub_capacity():
    original_capacity = next(
        hub["available_capacity"]
        for hub in client.get("/hubs").json()
        if hub["id"] == "HUB002"
    )

    response = client.patch(
        "/hubs/HUB002",
        json={"available_capacity": 5},
    )

    assert response.status_code == 200
    assert response.json()["hub"]["available_capacity"] == 5

    client.patch(
        "/hubs/HUB002",
        json={"available_capacity": original_capacity},
    )


def test_unknown_hub_returns_404():
    response = client.patch(
        "/hubs/HUB999",
        json={"is_open": False},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Hub not found"


def test_negative_capacity_returns_422():
    response = client.patch(
        "/hubs/HUB001",
        json={"available_capacity": -1},
    )

    assert response.status_code == 422


def test_request_rejects_whitespace_id():
    response = client.post(
        "/requests",
        json={
            "id": "   ",
            "latitude": 17.385,
            "longitude": 78.4867,
            "urgency": "high",
            "required_facilities": ["water"],
        },
    )

    assert response.status_code == 422


def test_request_rejects_invalid_urgency():
    response = client.post(
        "/requests",
        json={
            "id": "REQ_TEST",
            "latitude": 17.385,
            "longitude": 78.4867,
            "urgency": "urgent",
        },
    )

    assert response.status_code == 422


def test_hub_rejects_whitespace_name():
    response = client.post(
        "/hubs",
        json={
            "id": "HUB_TEST",
            "name": "   ",
            "latitude": 17.385,
            "longitude": 78.4867,
            "available_capacity": 2,
        },
    )

    assert response.status_code == 422


def test_hub_rejects_invalid_coordinates():
    response = client.post(
        "/hubs",
        json={
            "id": "HUB_TEST",
            "name": "Test Hall",
            "latitude": 100,
            "longitude": 78.4867,
            "available_capacity": 2,
        },
    )

    assert response.status_code == 422


def test_request_rejects_empty_facility_name():
    response = client.post(
        "/requests",
        json={
            "id": "REQ_TEST",
            "latitude": 17.385,
            "longitude": 78.4867,
            "urgency": "high",
            "required_facilities": ["water", "   "],
        },
    )

    assert response.status_code == 422


def test_hub_rejects_empty_facility_name():
    response = client.post(
        "/hubs",
        json={
            "id": "HUB_TEST",
            "name": "Test Hall",
            "latitude": 17.385,
            "longitude": 78.4867,
            "available_capacity": 2,
            "facilities": ["seating", "   "],
        },
    )

    assert response.status_code == 422
