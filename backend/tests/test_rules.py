"""Clinical rules engine tests."""

from app.models import ClinicalExtraction, FhirFetchStatus, FhirPatientSummary
from app.nlp import extract_clinical_entities
from app.rules import evaluate_rules


def _patient_ok(**kwargs) -> FhirPatientSummary:
    base = dict(
        status=FhirFetchStatus.OK,
        patient_id="syn-001",
        display_name="Ama Mensah",
        gender="female",
        birth_date="1988-04-12",
        conditions=["Hypertension"],
        allergies=["Penicillin"],
        medications=["Amlodipine"],
    )
    base.update(kwargs)
    return FhirPatientSummary(**base)


def test_missing_vitals_rule():
    notes = "Fever and headache for two days. No vitals documented."
    extraction = extract_clinical_entities(notes)
    prompts = evaluate_rules(extraction, _patient_ok(), notes)
    ids = {p.rule_id for p in prompts}
    assert "RULE-MISS-01" in ids
    assert "RULE-SAFE-01" in ids


def test_negated_fever_rule():
    notes = "No fever. Headache only. Blood pressure 120/80."
    extraction = extract_clinical_entities(notes)
    prompts = evaluate_rules(extraction, _patient_ok(allergies=["Penicillin"]), notes)
    ids = {p.rule_id for p in prompts}
    assert "RULE-SAFE-02" in ids
    assert "RULE-SAFE-01" not in ids


def test_penicillin_allergy_conflict_rule():
    notes = "Sore throat. Considering amoxicillin. No fever."
    extraction = extract_clinical_entities(notes)
    prompts = evaluate_rules(extraction, _patient_ok(), notes)
    ids = {p.rule_id for p in prompts}
    assert "RULE-SAFE-04" in ids


def test_prompts_include_rationale_and_rule_id():
    notes = "Chest pain and shortness of breath."
    extraction = extract_clinical_entities(notes)
    prompts = evaluate_rules(extraction, _patient_ok(allergies=[]), notes)
    assert prompts
    for prompt in prompts:
        assert prompt.rule_id
        assert prompt.rationale
        assert prompt.title
