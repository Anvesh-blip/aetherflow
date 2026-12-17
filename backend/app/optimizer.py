
import networkx as nx

from backend.app.distance import calculate_distance


URGENCY_PENALTY = {
    "high": 100000,
    "medium": 50000,
    "low": 20000,
}


def is_eligible(request, hub):
    """Check whether a hub satisfies a request's requirements."""

    if not hub["is_open"]:
        return False

    if hub["available_capacity"] <= 0:
        return False

    if request["accessibility_required"] and not hub["accessible"]:
        return False

    required = set(request["required_facilities"])
    available = set(hub["facilities"])

    if not required.issubset(available):
        return False

    return True


def calculate_assignment_cost(request, hub):
    """Calculate the cost of assigning a request to a hub."""

    distance = calculate_distance(
        request["latitude"],
        request["longitude"],
        hub["latitude"],
        hub["longitude"],
    )

    preferred = set(request["preferred_facilities"])
    available = set(hub["facilities"])

    missing_preferences = len(preferred - available)

    distance_cost = int(distance * 1000)
    preference_cost = missing_preferences * 200

    return distance_cost + preference_cost


def optimize_assignments(requests, hubs):
    """Assign requests to hubs using minimum-cost flow."""

    graph = nx.DiGraph()

    source = "SOURCE"
    sink = "SINK"

    total_requests = len(requests)

    graph.add_node(source, demand=-total_requests)
    graph.add_node(sink, demand=total_requests)

    # Add request and unassigned paths.
    for request in requests:
        request_id = request["id"]
        request_node = f"REQ_{request_id}"

        graph.add_node(request_node, demand=0)

        graph.add_edge(
            source,
            request_node,
            capacity=1,
            weight=0,
        )

        # Allow a request to remain unassigned.
        graph.add_edge(
            request_node,
            sink,
            capacity=1,
            weight=URGENCY_PENALTY[request["urgency"]],
        )

    # Add eligible request-to-hub paths.
    for request in requests:
        request_node = f"REQ_{request['id']}"

        for hub in hubs:
            if not is_eligible(request, hub):
                continue

            hub_node = f"HUB_{hub['id']}"

            if hub_node not in graph:
                graph.add_node(hub_node, demand=0)

            cost = calculate_assignment_cost(request, hub)

            graph.add_edge(
                request_node,
                hub_node,
                capacity=1,
                weight=cost,
            )

    # Connect hubs to the sink with their capacity.
    for hub in hubs:
        if not hub["is_open"] or hub["available_capacity"] <= 0:
            continue

        hub_node = f"HUB_{hub['id']}"

        if hub_node in graph:
            graph.add_edge(
                hub_node,
                sink,
                capacity=hub["available_capacity"],
                weight=0,
            )

    # Solve the minimum-cost flow problem.
    flow = nx.min_cost_flow(graph)

    assignments = []
    unassigned = []

    for request in requests:
        request_id = request["id"]
        request_node = f"REQ_{request_id}"

        assigned_hub = None

        for hub in hubs:
            hub_node = f"HUB_{hub['id']}"

            if (
                hub_node in flow[request_node]
                and flow[request_node][hub_node] == 1
            ):
                assigned_hub = hub
                break

        if assigned_hub:
            distance = calculate_distance(
                request["latitude"],
                request["longitude"],
                assigned_hub["latitude"],
                assigned_hub["longitude"],
            )

            assignments.append({
                "request_id": request_id,
                "hub_id": assigned_hub["id"],
                "hub_name": assigned_hub["name"],
                "distance_km": distance,
                "status": "assigned",
            })
        else:
            unassigned.append({
                "request_id": request_id,
                "reason": "No eligible hub or available capacity",
                "status": "unassigned",
            })


    # Calculate optimization metrics.
    total_distance = round(
        sum(item["distance_km"] for item in assignments),
        2,
    )

    assignment_rate = (
        round((len(assignments) / total_requests) * 100, 2)
        if total_requests > 0
        else 0
    )

    # Calculate utilization for each hub.
    hub_utilization = []

    for hub in hubs:
        assigned_count = sum(
            1
            for item in assignments
            if item["hub_id"] == hub["id"]
        )

        capacity = hub["available_capacity"]

        utilization_percent = (
            round((assigned_count / capacity) * 100, 2)
            if capacity > 0
            else None
        )

        hub_utilization.append({
            "hub_id": hub["id"],
            "hub_name": hub["name"],
            "capacity": capacity,
            "assigned_count": assigned_count,
            "utilization_percent": utilization_percent,
        })

    return {
        "assignments": assignments,
        "unassigned": unassigned,
        "total_requests": total_requests,
        "assigned_count": len(assignments),
        "unassigned_count": len(unassigned),
        "metrics": {
            "assignment_rate": assignment_rate,
            "total_distance_km": total_distance,
            "hub_utilization": hub_utilization,
        },
    }
