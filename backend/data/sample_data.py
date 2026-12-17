
REQUESTS = [
    {
        "id": "REQ001",
        "latitude": 17.3850,
        "longitude": 78.4867,
        "urgency": "high",
        "accessibility_required": True,
        "required_facilities": ["seating", "water"],
        "preferred_facilities": ["blanket"],
    },
    {
        "id": "REQ002",
        "latitude": 17.4000,
        "longitude": 78.4800,
        "urgency": "medium",
        "accessibility_required": False,
        "required_facilities": ["water"],
        "preferred_facilities": [],
    },
    {
        "id": "REQ003",
        "latitude": 17.3700,
        "longitude": 78.5000,
        "urgency": "low",
        "accessibility_required": False,
        "required_facilities": ["seating"],
        "preferred_facilities": ["blanket"],
    },
]

HUBS = [
    {
        "id": "HUB001",
        "name": "Community Hall A",
        "latitude": 17.3900,
        "longitude": 78.4800,
        "available_capacity": 2,
        "is_open": True,
        "accessible": True,
        "facilities": ["seating", "water", "blanket"],
    },
    {
        "id": "HUB002",
        "name": "Community Hall B",
        "latitude": 17.4100,
        "longitude": 78.4900,
        "available_capacity": 1,
        "is_open": True,
        "accessible": False,
        "facilities": ["seating", "water"],
    },
]
