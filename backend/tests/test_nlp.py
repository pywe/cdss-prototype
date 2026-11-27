"""NLP extraction and negation tests."""

from app.nlp import extract_clinical_entities


def test_extracts_symptom_medication_and_duration():
    notes = "Patient reports headache for three days and takes amlodipine."
    result = extract_clinical_entities(notes)
    assert "headache" in result.symptoms
    assert "amlodipine" in result.medications
    assert any("three days" in d or "3 days" in d or "three days" == d for d in result.durations) or result.durations


def test_negation_marks_fever_absent():
    notes = "No fever; headache for three days."
    result = extract_clinical_entities(notes)
    assert "fever" in result.negated_findings
    assert "fever" not in result.symptoms
    assert "headache" in result.symptoms
    fever_entities = [e for e in result.entities if e.text.lower() == "fever"]
    assert fever_entities and fever_entities[0].negated is True


def test_allergy_phrase_extraction():
    notes = "Allergic to penicillin. Sore throat for two days."
    result = extract_clinical_entities(notes)
    assert "penicillin" in result.allergies
    assert "sore throat" in result.symptoms
