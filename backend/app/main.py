"""FastAPI backend coordinating FHIR, NLP, rules, and clinician review."""

from __future__ import annotations

import uuid
from pathlib import Path
from typing import Any, Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from .audit import get_audit_store
from .fhir_adapter import FhirAdapter
from .fhir_store import get_fhir_store
from .models import (
    AuditRecord,
    ConsultationRequest,
    ConsultationResponse,
    ReviewActionRequest,
)
from .nlp import extract_clinical_entities
from .rules import evaluate_rules

# Prefer the Vite production build when present; fall back to legacy static HTML.
FRONTEND_DIST = Path(__file__).resolve().parents[2] / "frontend" / "dist"
FRONTEND_LEGACY = Path(__file__).resolve().parents[2] / "frontend-legacy"

app = FastAPI(
    title="CDSS Prototype",
    description=(
        "AI-assisted clinical decision support for simulated telemedicine consultations. "
        "Advisory prompts only; clinician review required. No commercial LLM APIs. "
        "Includes an embedded FHIR R4 store for local demos (Docker optional)."
    ),
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

fhir_adapter = FhirAdapter()
# In-memory consultation cache for demo review linkage
_CONSULTATIONS: dict[str, ConsultationResponse] = {}


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "fhir_mode": "embedded" if fhir_adapter.uses_embedded else "http"}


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


@app.get("/consultations/{consultation_id}", response_model=ConsultationResponse)
def get_consultation(consultation_id: str) -> ConsultationResponse:
    result = _CONSULTATIONS.get(consultation_id)
    if not result:
        raise HTTPException(status_code=404, detail="Consultation not found")
    return result


@app.post("/reviews", response_model=AuditRecord)
def record_review_action(payload: ReviewActionRequest) -> AuditRecord:
    """Accept, modify, or reject a prompt and persist an audit record."""
    consultation = _CONSULTATIONS.get(payload.consultation_id)
    # In-memory consultations are cleared on reload; still allow audit writes when the
    # client holds a consultation_id from an earlier response.
    if consultation:
        known_rules = {p.rule_id for p in consultation.prompts}
        if payload.prompt_rule_id not in known_rules:
            raise HTTPException(status_code=400, detail="Unknown prompt_rule_id for this consultation")
    elif not payload.consultation_id.strip():
        raise HTTPException(status_code=404, detail="Consultation not found")

    if payload.action.value == "modify" and not (payload.modified_text or "").strip():
        raise HTTPException(status_code=400, detail="modified_text is required for modify actions")

    return get_audit_store().record(payload)


@app.get("/reviews/{consultation_id}", response_model=list[AuditRecord])
def list_reviews(consultation_id: str) -> list[AuditRecord]:
    return get_audit_store().list_for_consultation(consultation_id)


@app.get("/reviews", response_model=list[AuditRecord])
def list_all_reviews(limit: int = 100) -> list[AuditRecord]:
    return get_audit_store().list_all(limit=limit)


# --- Embedded FHIR R4 HTTP surface (for curl / Postman / Chapter 4 figures) ---


@app.get("/fhir/metadata")
def fhir_metadata() -> dict[str, Any]:
    return get_fhir_store().capability_statement()


@app.get("/fhir/Patient/{patient_id}")
def fhir_patient(patient_id: str) -> JSONResponse:
    resource = get_fhir_store().get("Patient", patient_id)
    if resource is None:
        return JSONResponse(
            status_code=404,
            content={
                "resourceType": "OperationOutcome",
                "issue": [{"severity": "error", "code": "not-found", "diagnostics": f"Patient/{patient_id} not found"}],
            },
        )
    return JSONResponse(content=resource)


@app.get("/fhir/{resource_type}")
def fhir_search(resource_type: str, patient: Optional[str] = Query(default=None)) -> dict[str, Any]:
    store = get_fhir_store()
    if resource_type not in store.resources:
        raise HTTPException(status_code=404, detail=f"Unsupported resource type: {resource_type}")
    if patient:
        entries = store.search_by_patient(resource_type, patient)
    else:
        entries = list(store.resources[resource_type].values())
    return {
        "resourceType": "Bundle",
        "type": "searchset",
        "total": len(entries),
        "entry": [{"resource": item} for item in entries],
    }


@app.post("/fhir/reload")
def fhir_reload() -> dict[str, str]:
    get_fhir_store().reload()
    return {"status": "reloaded"}


if FRONTEND_DIST.exists():
    app.mount("/assets", StaticFiles(directory=FRONTEND_DIST / "assets"), name="assets")

    @app.get("/")
    def serve_ui() -> FileResponse:
        return FileResponse(FRONTEND_DIST / "index.html")
elif FRONTEND_LEGACY.exists():
    app.mount("/static", StaticFiles(directory=FRONTEND_LEGACY), name="static")

    @app.get("/")
    def serve_legacy_ui() -> FileResponse:
        return FileResponse(FRONTEND_LEGACY / "index.html")
