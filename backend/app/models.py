"""Request and response models for the consultation CDSS API."""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


class ReviewActionType(str, Enum):
    ACCEPT = "accept"
    MODIFY = "modify"
    REJECT = "reject"


class ConsultationRequest(BaseModel):
    """Validated consultation submission from the clinician interface."""

    patient_id: str = Field(..., min_length=1, description="Synthetic FHIR Patient id")
    consultation_notes: str = Field(..., min_length=1, description="Free-text consultation note")


class ExtractedEntity(BaseModel):
    text: str
    label: str
    negated: bool = False
    start: int = 0
    end: int = 0


class ClinicalExtraction(BaseModel):
    entities: list[ExtractedEntity] = Field(default_factory=list)
    symptoms: list[str] = Field(default_factory=list)
    medications: list[str] = Field(default_factory=list)
    allergies: list[str] = Field(default_factory=list)
    negated_findings: list[str] = Field(default_factory=list)
    durations: list[str] = Field(default_factory=list)
    vitals_mentioned: list[str] = Field(default_factory=list)


class ClinicalPrompt(BaseModel):
    rule_id: str
    title: str
    rationale: str
    severity: str = "info"
    source: str = "Ghana STG / EML (prototype mapping)"


class FhirFetchStatus(str, Enum):
    OK = "ok"
    MISSING = "missing"
    EMPTY = "empty"
    FAILED = "failed"


class FhirPatientSummary(BaseModel):
    status: FhirFetchStatus
    patient_id: str
    display_name: Optional[str] = None
    gender: Optional[str] = None
    birth_date: Optional[str] = None
    conditions: list[str] = Field(default_factory=list)
    allergies: list[str] = Field(default_factory=list)
    medications: list[str] = Field(default_factory=list)
    detail: Optional[str] = None
    raw_resource: Optional[dict[str, Any]] = None


class ConsultationResponse(BaseModel):
    consultation_id: str
    patient: FhirPatientSummary
    extraction: ClinicalExtraction
    prompts: list[ClinicalPrompt]
    disclaimer: str = (
        "Advisory decision support only. Outputs require clinician review and may be incomplete or incorrect."
    )


class ReviewActionRequest(BaseModel):
    consultation_id: str
    prompt_rule_id: str
    action: ReviewActionType
    modified_text: Optional[str] = None
    clinician_note: Optional[str] = None


class AuditRecord(BaseModel):
    id: int
    consultation_id: str
    prompt_rule_id: str
    action: ReviewActionType
    modified_text: Optional[str] = None
    clinician_note: Optional[str] = None
    timestamp: datetime
