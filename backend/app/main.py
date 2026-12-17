import logging
import json
from pathlib import Path
from fastapi import FastAPI, HTTPException
from typing import Literal
from pydantic import BaseModel, Field, field_validator

from backend.app.optimizer import optimize_assignments
from backend.data.sample_data import (
    REQUESTS as SAMPLE_REQUESTS,
    HUBS as SAMPLE_HUBS,
)
logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent.parent
STORAGE_DIR = BASE_DIR / "storage"

REQUESTS_FILE = STORAGE_DIR / "requests.json"
HUBS_FILE = STORAGE_DIR / "hubs.json"

STORAGE_DIR.mkdir(exist_ok=True)


def load_data(file_path, fallback):
    if file_path.exists():
        with file_path.open("r", encoding="utf-8") as file:
            return json.load(file)
    return fallback


def save_data(file_path, data):
    with file_path.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)


REQUESTS = load_data(REQUESTS_FILE, SAMPLE_REQUESTS)
HUBS = load_data(HUBS_FILE, SAMPLE_HUBS)



class RequestCreate(BaseModel):
    id: str = Field(min_length=1)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    urgency: Literal["high", "medium", "low"]
    accessibility_required: bool = False
    required_facilities: list[str] = Field(default_factory=list)
    preferred_facilities: list[str] = Field(default_factory=list)

    @field_validator("id")
    @classmethod
    def validate_id(cls, value):
        value = value.strip()
        if not value:
            raise ValueError("Request ID cannot be empty")
        return value
    @field_validator(
        "required_facilities",
        "preferred_facilities",
    )
    @classmethod
    def validate_facilities(cls, values):
        values = [value.strip() for value in values]

        if any(not value for value in values):
            raise ValueError("Facility names cannot be empty")

        return values






class HubCreate(BaseModel):
    id: str = Field(min_length=1)
    name: str = Field(min_length=1)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    available_capacity: int = Field(ge=0)
    is_open: bool = True
    accessible: bool = False
    facilities: list[str] = Field(default_factory=list)

    @field_validator("id", "name")
    @classmethod
    def validate_text_fields(cls, value):
        value = value.strip()
        if not value:
            raise ValueError("This field cannot be empty")
        return value
    @field_validator("facilities")
    @classmethod
    def validate_facilities(cls, values):
        values = [value.strip() for value in values]

        if any(not value for value in values):
            raise ValueError("Facility names cannot be empty")

        return values



class HubUpdate(BaseModel):
    is_open: bool | None = None
    available_capacity: int | None = Field(default=None, ge=0)


app = FastAPI(
    title="AETHERFLOW API",
    description="Intelligent Community Resource Optimization",
    version="1.0.0",
)


@app.get("/")
def home():
    return {
        "project": "AETHERFLOW",
        "message": "Community Resource Optimization API is running",
        "status": "active",
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/hubs")
def get_hubs():
    return HUBS

@app.get("/requests")
def get_requests():
    return REQUESTS


@app.post("/requests")
def add_request(request: RequestCreate):
    if any(r["id"] == request.id for r in REQUESTS):
        raise HTTPException(status_code=409, detail="Request ID already exists")

    new_request = request.model_dump()
    REQUESTS.append(new_request)
    save_data(REQUESTS_FILE, REQUESTS)

    return {
        "message": "Request added successfully",
        "request": new_request,
    }


@app.post("/hubs")
def add_hub(hub: HubCreate):
    if any(h["id"] == hub.id for h in HUBS):
        raise HTTPException(status_code=409, detail="Hub ID already exists")

    new_hub = hub.model_dump()
    HUBS.append(new_hub)
    save_data(HUBS_FILE, HUBS)

    return {
        "message": "Hub added successfully",
        "hub": new_hub,
    }

@app.patch("/hubs/{hub_id}")
def update_hub(hub_id: str, updates: HubUpdate):
    for hub in HUBS:
        if hub["id"] == hub_id:
            update_data = updates.model_dump(exclude_unset=True)

            if not update_data:
                raise HTTPException(
                    status_code=400,
                    detail="No update fields provided",
                )

            hub.update(update_data)
            save_data(HUBS_FILE, HUBS)

            return {
                "message": "Hub updated successfully",
                "hub": hub,
            }

    raise HTTPException(
        status_code=404,
        detail="Hub not found",
    )

@app.post("/optimize")
def run_optimization():
    try:
        return optimize_assignments(REQUESTS, HUBS)
    except Exception:
        logger.exception("AETHERFLOW optimization failed")
        raise HTTPException(
            status_code=500,
            detail="Optimization failed. Please try again later.",
        )


@app.post("/simulate/disruption")
def simulate_disruption(hub_id: str):
    updated_hubs = [
        {
            **hub,
            "is_open": False if hub["id"] == hub_id else hub["is_open"],
        }
        for hub in HUBS
    ]

    if not any(hub["id"] == hub_id for hub in HUBS):
        raise HTTPException(
            status_code=404,
            detail="Hub not found",
        )

    try:
        return optimize_assignments(REQUESTS, updated_hubs)
    except Exception:
        logger.exception("AETHERFLOW disruption simulation failed")
        raise HTTPException(
            status_code=500,
            detail="Disruption simulation failed. Please try again later.",
        )
