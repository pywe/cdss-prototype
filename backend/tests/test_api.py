"""API, review/audit, and FHIR adapter behaviour tests."""

from __future__ import annotations

from unittest.mock import patch

import httpx
import pytest
from fastapi.testclient import TestClient

from app.audit import AuditStore
from app.fhir_adapter import FhirAdapter
from app.main import app
from app.models import FhirFetchStatus, FhirPatientSummary


@pytest.fixture()
def client(tmp_path, monkeypatch):
    store = AuditStore(db_path=tmp_path / "audit.db")
    monkeypatch.setattr("app.main.get_audit_store", lambda: store)
    monkeypatch.setattr("app.audit.get_audit_store", lambda: store)
    return TestClient(app)


def _fake_patient(status: FhirFetchStatus = FhirFetchStatus.OK) -> FhirPatientSummary:
    return FhirPatientSummary(
        status=status,
        patient_id="syn-001",
        display_name="Ama Mensah",
        gender="female",
        birth_date="1988-04-12",
        conditions=["Hypertension"],
        allergies=["Penicillin"],
        medications=["Amlodipine"],
        detail=None if status == FhirFetchStatus.OK else "missing",
        raw_resource={"resourceType": "Patient", "id": "syn-001"},
    )


def test_consultation_endpoint_returns_extraction_and_prompts(client):
    with patch.object(FhirAdapter, "get_patient_bundle", return_value=_fake_patient()):
        response = client.post(
            "/consultations",
            json={
                "patient_id": "syn-001",
                "consultation_notes": "No fever; headache for three days. Takes amlodipine.",
            },
        )
    assert response.status_code == 200
    data = response.json()
    assert data["consultation_id"]
    assert data["patient"]["display_name"] == "Ama Mensah"
    assert "fever" in data["extraction"]["negated_findings"]
    assert "headache" in data["extraction"]["symptoms"]
    assert isinstance(data["prompts"], list)
    assert data["prompts"]
    assert "rule_id" in data["prompts"][0]


def test_validation_rejects_empty_notes(client):
    response = client.post(
        "/consultations",
        json={"patient_id": "syn-001", "consultation_notes": ""},
    )
    assert response.status_code == 422


def test_accept_modify_reject_audit_trail(client):
    with patch.object(FhirAdapter, "get_patient_bundle", return_value=_fake_patient()):
        created = client.post(
            "/consultations",
            json={
                "patient_id": "syn-001",
                "consultation_notes": "Fever and headache. No blood pressure recorded.",
            },
        ).json()

    consultation_id = created["consultation_id"]
    rule_id = created["prompts"][0]["rule_id"]

    accept = client.post(
        "/reviews",
        json={
            "consultation_id": consultation_id,
            "prompt_rule_id": rule_id,
            "action": "accept",
        },
    )
    assert accept.status_code == 200
    assert accept.json()["action"] == "accept"

    modify = client.post(
        "/reviews",
        json={
            "consultation_id": consultation_id,
            "prompt_rule_id": rule_id,
            "action": "modify",
            "modified_text": "Clinician-adjusted: check malaria RDT first.",
        },
    )
    assert modify.status_code == 200
    assert modify.json()["modified_text"]

    reject = client.post(
        "/reviews",
        json={
            "consultation_id": consultation_id,
            "prompt_rule_id": rule_id,
            "action": "reject",
            "clinician_note": "Not clinically relevant for this case.",
        },
    )
    assert reject.status_code == 200

    audit = client.get(f"/reviews/{consultation_id}")
    assert audit.status_code == 200
    actions = [row["action"] for row in audit.json()]
    assert actions == ["accept", "modify", "reject"]


def test_fhir_adapter_distinguishes_missing_patient():
    adapter = FhirAdapter(base_url="http://fhir.test/fhir")

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(404, json={"resourceType": "OperationOutcome"})

    transport = httpx.MockTransport(handler)
    with patch.object(adapter, "_client", lambda: httpx.Client(transport=transport, base_url=adapter.base_url)):
        summary = adapter.get_patient_bundle("missing-id")
    assert summary.status == FhirFetchStatus.MISSING


def test_fhir_adapter_ok_patient_mapping():
    adapter = FhirAdapter(base_url="http://fhir.test/fhir")
    patient = {
        "resourceType": "Patient",
        "id": "syn-001",
        "name": [{"family": "Mensah", "given": ["Ama"]}],
        "gender": "female",
        "birthDate": "1988-04-12",
    }

    def handler(request: httpx.Request) -> httpx.Response:
        path = request.url.path
        if path.endswith("/Patient/syn-001"):
            return httpx.Response(200, json=patient)
        return httpx.Response(200, json={"resourceType": "Bundle", "entry": []})

    transport = httpx.MockTransport(handler)
    with patch.object(adapter, "_client", lambda: httpx.Client(transport=transport, base_url=adapter.base_url)):
        summary = adapter.get_patient_bundle("syn-001")
    assert summary.status == FhirFetchStatus.OK
    assert summary.display_name == "Ama Mensah"
    assert summary.gender == "female"


def test_embedded_fhir_patient_and_http_surface(client):
    adapter = FhirAdapter(base_url="embedded")
    summary = adapter.get_patient_bundle("syn-001")
    assert summary.status == FhirFetchStatus.OK
    assert summary.display_name == "Ama Mensah"
    assert "Penicillin" in summary.allergies

    missing = adapter.get_patient_bundle("does-not-exist")
    assert missing.status == FhirFetchStatus.MISSING

    response = client.get("/fhir/Patient/syn-001")
    assert response.status_code == 200
    assert response.json()["resourceType"] == "Patient"
    assert response.json()["id"] == "syn-001"

    bundle = client.get("/fhir/AllergyIntolerance", params={"patient": "syn-001"})
    assert bundle.status_code == 200
    assert bundle.json()["total"] >= 1
