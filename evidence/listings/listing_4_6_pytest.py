# Listing 4.6 — Representative pytest assertions for extraction, missing-information
# rules, and API / FHIR behaviour. Source: backend/tests/test_nlp.py, test_rules.py,
# test_api.py (excerpts)

def test_negation_marks_fever_absent():
    notes = "No fever; headache for three days."
    result = extract_clinical_entities(notes)
    assert "fever" in result.negated_findings
    assert "fever" not in result.symptoms
    assert "headache" in result.symptoms


def test_missing_vitals_rule():
    notes = "Fever and headache for two days. No vitals documented."
    extraction = extract_clinical_entities(notes)
    prompts = evaluate_rules(extraction, _patient_ok(), notes)
    ids = {p.rule_id for p in prompts}
    assert "RULE-MISS-01" in ids
    assert "RULE-SAFE-01" in ids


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
    assert "fever" in data["extraction"]["negated_findings"]
    assert "headache" in data["extraction"]["symptoms"]
    assert data["prompts"] and "rule_id" in data["prompts"][0]


def test_embedded_fhir_patient_and_http_surface(client):
    adapter = FhirAdapter(base_url="embedded")
    summary = adapter.get_patient_bundle("syn-001")
    assert summary.status == FhirFetchStatus.OK
    assert summary.display_name == "Ama Mensah"

    response = client.get("/fhir/Patient/syn-001")
    assert response.status_code == 200
    assert response.json()["resourceType"] == "Patient"
