
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List

from backend.database import (
    save_severity_assessment,
    get_severity_assessments
)

router = APIRouter(
    prefix="/severity",
    tags=["Severity Assessment"]
)


class SeverityAssessmentRequest(BaseModel):
    assessment: str
    urgent_indicators: List[str] = []
    observations: List[str] = []
    recommendation: str
    requires_operator_review: bool = True


@router.post("/{incident_id}")
def create_severity_assessment(
    incident_id: str,
    data: SeverityAssessmentRequest
):
    try:
        result = save_severity_assessment(
            incident_id,
            data.model_dump()
        )

        return {
            "message": "Severity assessment saved successfully",
            "assessment": result
        }

    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))


@router.get("/{incident_id}")
def get_assessments(incident_id: str):

    assessments = get_severity_assessments(incident_id)

    return {
        "incident_id": incident_id,
        "total_assessments": len(assessments),
        "assessments": assessments
    }
