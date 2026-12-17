
from fastapi.testclient import TestClient

import backend.app.main as main

client = TestClient(main.app)


def test_optimize_endpoint_returns_assignments(monkeypatch):
    test_requests = [
        {
            "id": "REQ_TEST",
            "latitude": 17.385,
            "longitude": 78.4867,
            "urgency": "high",
            "accessibility_required": False,
            "required_facilities": ["water"],
            "preferred_facilities": [],
        }
    ]

    test_hubs = [
        {
            "id": "HUB_TEST",
            "name": "Integration Test Hall",
            "latitude": 17.386,
            "longitude": 78.487,
            "available_capacity": 2,
            "is_open": True,
            "accessible": True,
            "facilities": ["water"],
        }
    ]

    monkeypatch.setattr(main, "REQUESTS", test_requests)
    monkeypatch.setattr(main, "HUBS", test_hubs)

    response = client.post("/optimize")

    assert response.status_code == 200

    result = response.json()

    assert result["total_requests"] == 1
    assert result["assigned_count"] == 1
    assert result["unassigned_count"] == 0
    assert result["metrics"]["assignment_rate"] == 100.0
    assert result["metrics"]["total_distance_km"] >= 0
    assert len(result["metrics"]["hub_utilization"]) == 1
    assert len(result["assignments"]) == 1
    assert result["assignments"][0]["request_id"] == "REQ_TEST"
    assert result["assignments"][0]["hub_id"] == "HUB_TEST"


def test_disruption_endpoint_reoptimizes_assignments(monkeypatch):
    test_requests = [
        {
            "id": "REQ_RELAY",
            "latitude": 17.385,
            "longitude": 78.4867,
            "urgency": "high",
            "accessibility_required": False,
            "required_facilities": ["water"],
            "preferred_facilities": [],
        }
    ]

    test_hubs = [
        {
            "id": "HUB_CLOSED",
            "name": "Primary Hall",
            "latitude": 17.386,
            "longitude": 78.487,
            "available_capacity": 2,
            "is_open": True,
            "accessible": True,
            "facilities": ["water"],
        },
        {
            "id": "HUB_BACKUP",
            "name": "Backup Hall",
            "latitude": 17.387,
            "longitude": 78.488,
            "available_capacity": 2,
            "is_open": True,
            "accessible": True,
            "facilities": ["water"],
        },
    ]

    monkeypatch.setattr(main, "REQUESTS", test_requests)
    monkeypatch.setattr(main, "HUBS", test_hubs)

    response = client.post(
        "/simulate/disruption",
        params={"hub_id": "HUB_CLOSED"},
    )

    assert response.status_code == 200

    result = response.json()

    assert result["total_requests"] == 1
    assert result["assigned_count"] == 1
    assert result["unassigned_count"] == 0

    assignment = result["assignments"][0]

    assert assignment["request_id"] == "REQ_RELAY"
    assert assignment["hub_id"] == "HUB_BACKUP"

