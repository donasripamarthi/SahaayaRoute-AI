
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from datetime import datetime, timezone
from uuid import uuid4
from typing import Literal
from pydantic import BaseModel
from backend.database import update_accident_status
from backend.database import save_accident, get_all_accidents

router = APIRouter(prefix="/accidents", tags=["Accidents"])

class AccidentReport(BaseModel):
    reporter_name: str = Field(min_length=2)
    phone: str = Field(min_length=10)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    description: str = Field(min_length=5)
    severity: str = "unknown"
class StatusUpdate(BaseModel):
    status: Literal["verified", "rejected"]
@router.post("/report")
def report_accident(report: AccidentReport):
    incident = {
        "incident_id": str(uuid4()),
        **report.model_dump(),
        "reported_at": datetime.now(timezone.utc).isoformat(),
        "status": "pending_verification"
    }

    save_accident(incident)

    return {
        "message": "Accident report submitted successfully",
        "incident": incident
    }

@router.get("/")
def get_accidents():
    incidents = get_all_accidents()
    return {
        "total": len(incidents),
        "incidents": incidents
    }

@router.get("/{incident_id}")
def get_accident(incident_id: str):
    for incident in get_all_accidents():
        if incident["incident_id"] == incident_id:
            return incident

    raise HTTPException(status_code=404, detail="Incident not found")

@router.patch("/{incident_id}/status")
def update_status(
    incident_id: str,
    update: StatusUpdate
):
    success = update_accident_status(
        incident_id,
        update.status
    )

    if not success:
        raise HTTPException(
            status_code=404,
            detail="Accident report not found"
        )

    return {
        "message": "Incident status updated successfully",
        "incident_id": incident_id,
        "status": update.status
    }
