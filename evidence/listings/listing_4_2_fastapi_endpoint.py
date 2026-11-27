# Listing 4.2 — FastAPI request model and consultation endpoint
# Source: backend/app/models.py and backend/app/main.py

from pydantic import BaseModel, Field


class ConsultationRequest(BaseModel):
    """Validated consultation submission from the clinician interface."""

    patient_id: str = Field(..., min_length=1, description="Synthetic FHIR Patient id")
    consultation_notes: str = Field(..., min_length=1, description="Free-text consultation note")


@app.post("/consultations", response_model=ConsultationResponse)
def create_consultation(payload: ConsultationRequest) -> ConsultationResponse:
    """Validate input, fetch FHIR patient data, run NLP + rules, return structured prompts."""
    patient = fhir_adapter.get_patient_bundle(payload.patient_id)
    extraction = extract_clinical_entities(payload.consultation_notes)
    prompts = evaluate_rules(extraction, patient, payload.consultation_notes)

    consultation_id = str(uuid.uuid4())
    response = ConsultationResponse(
        consultation_id=consultation_id,
        patient=patient,
        extraction=extraction,
        prompts=prompts,
    )
    _CONSULTATIONS[consultation_id] = response
    return response
