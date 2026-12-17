
from backend.app.optimizer import optimize_assignments


def create_request(
    request_id="REQ001",
    accessibility_required=False,
    required_facilities=None,
):
    return {
        "id": request_id,
        "latitude": 17.3850,
        "longitude": 78.4867,
        "urgency": "high",
        "accessibility_required": accessibility_required,
        "required_facilities": required_facilities or ["water"],
        "preferred_facilities": [],
    }


def create_hub(
    hub_id="HUB001",
    capacity=1,
    is_open=True,
    accessible=True,
    facilities=None,
):
    return {
        "id": hub_id,
        "name": "Test Community Hall",
        "latitude": 17.3900,
        "longitude": 78.4800,
        "available_capacity": capacity,
        "is_open": is_open,
        "accessible": accessible,
        "facilities": facilities or ["water", "seating"],
    }


def test_normal_assignment():
    requests = [create_request()]
    hubs = [create_hub()]

    result = optimize_assignments(requests, hubs)

    assert result["assigned_count"] == 1
    assert result["unassigned_count"] == 0


def test_closed_hub_not_assigned():
    requests = [create_request()]
    hubs = [create_hub(is_open=False)]

    result = optimize_assignments(requests, hubs)

    assert result["assigned_count"] == 0
    assert result["unassigned_count"] == 1


def test_accessibility_requirement():
    requests = [
        create_request(accessibility_required=True)
    ]
    hubs = [
        create_hub(accessible=False)
    ]

    result = optimize_assignments(requests, hubs)

    assert result["assigned_count"] == 0
    assert result["unassigned_count"] == 1


def test_insufficient_capacity():
    requests = [
        create_request("REQ001"),
        create_request("REQ002"),
    ]
    hubs = [create_hub(capacity=1)]

    result = optimize_assignments(requests, hubs)

    assert result["assigned_count"] == 1
    assert result["unassigned_count"] == 1


def test_assignment_rate_metric():
    requests = [
        create_request("REQ001"),
        create_request("REQ002"),
    ]
    hubs = [create_hub(capacity=1)]

    result = optimize_assignments(requests, hubs)

    assert result["metrics"]["assignment_rate"] == 50.0


def test_total_distance_metric():
    requests = [create_request()]
    hubs = [create_hub()]

    result = optimize_assignments(requests, hubs)

    expected_distance = result["assignments"][0]["distance_km"]

    assert result["metrics"]["total_distance_km"] == expected_distance


def test_hub_utilization_metric():
    requests = [
        create_request("REQ001"),
        create_request("REQ002"),
    ]
    hubs = [create_hub(capacity=4)]

    result = optimize_assignments(requests, hubs)

    utilization = result["metrics"]["hub_utilization"][0]

    assert utilization["capacity"] == 4
    assert utilization["assigned_count"] == 2
    assert utilization["utilization_percent"] == 50.0


def test_zero_requests_metrics():
    result = optimize_assignments([], [create_hub()])

    assert result["total_requests"] == 0
    assert result["metrics"]["assignment_rate"] == 0
    assert result["metrics"]["total_distance_km"] == 0

