"""Version-controlled clinical rules informed by Ghana STG / EML themes."""

from __future__ import annotations

import re

from .models import ClinicalExtraction, ClinicalPrompt, FhirPatientSummary

RULE_VERSION = "stg-prototype-1.0"


def evaluate_rules(
    extraction: ClinicalExtraction,
    patient: FhirPatientSummary,
    notes: str,
) -> list[ClinicalPrompt]:
    """Generate advisory prompts with rule identifiers and rationale."""
    prompts: list[ClinicalPrompt] = []
    notes_lower = (notes or "").lower()

    # Missing-information checks
    if not extraction.vitals_mentioned and not re_search_vitals(notes_lower):
        prompts.append(
            ClinicalPrompt(
                rule_id="RULE-MISS-01",
                title="Missing vital signs",
                rationale=(
                    "No blood pressure, temperature, pulse, or SpO2 mentioned. "
                    "Ghana STG telemedicine-style assessment typically records key vitals before treatment decisions."
                ),
                severity="warning",
                source=f"Ghana STG assessment theme / {RULE_VERSION}",
            )
        )

    if "allerg" not in notes_lower and not extraction.allergies and not patient.allergies:
        prompts.append(
            ClinicalPrompt(
                rule_id="RULE-MISS-02",
                title="Allergy history not documented",
                rationale=(
                    "Consultation note and FHIR record do not confirm allergy status. "
                    "Confirm drug allergies before antimicrobial or analgesic prescribing."
                ),
                severity="warning",
                source=f"Ghana STG / EML safety theme / {RULE_VERSION}",
            )
        )

    # Negation-aware fever / malaria-style safety
    has_fever = "fever" in extraction.symptoms
    fever_negated = "fever" in extraction.negated_findings
    if has_fever and not fever_negated:
        prompts.append(
            ClinicalPrompt(
                rule_id="RULE-SAFE-01",
                title="Fever: consider malaria work-up",
                rationale=(
                    "Fever is affirmed in the note. In Ghana, febrile illness evaluation should consider "
                    "malaria testing and danger signs per STG guidance (advisory only)."
                ),
                severity="alert",
                source=f"Ghana STG malaria / febrile illness / {RULE_VERSION}",
            )
        )
    elif fever_negated:
        prompts.append(
            ClinicalPrompt(
                rule_id="RULE-SAFE-02",
                title="Fever negated in note",
                rationale=(
                    "NLP marked fever as negated (for example 'no fever'). "
                    "Do not treat as positive fever without clinician confirmation."
                ),
                severity="info",
                source=f"Negation / context handling / {RULE_VERSION}",
            )
        )

    # Escalation red flags
    red_flags = {"chest pain", "shortness of breath", "dyspnoea", "dyspnea", "vomiting"}
    present_flags = red_flags.intersection(extraction.symptoms)
    if present_flags:
        prompts.append(
            ClinicalPrompt(
                rule_id="RULE-SAFE-03",
                title="Possible escalation red flag",
                rationale=(
                    f"Note includes {', '.join(sorted(present_flags))}. "
                    "Consider urgent in-person assessment if severity or comorbidity warrants."
                ),
                severity="critical",
                source=f"Ghana STG escalation theme / {RULE_VERSION}",
            )
        )

    # Medication / allergy safety using FHIR + note
    fhir_allergies = {a.lower() for a in patient.allergies}
    note_allergies = {a.lower() for a in extraction.allergies}
    all_allergies = fhir_allergies | note_allergies
    meds = {m.lower() for m in extraction.medications} | {m.lower() for m in patient.medications}

    beta_lactam_mentioned = (
        "amoxicillin" in meds
        or "amoxicillin" in notes_lower
        or bool(re.search(r"\bpenicillin\s+(?:v|g|course|tablet|syrup)\b", notes_lower))
    )
    if "penicillin" in all_allergies and beta_lactam_mentioned:
        prompts.append(
            ClinicalPrompt(
                rule_id="RULE-SAFE-04",
                title="Penicillin allergy vs beta-lactam mention",
                rationale=(
                    "Patient allergy list or note indicates penicillin allergy while a beta-lactam "
                    "antibiotic is mentioned. Verify before prescribing (EML safety)."
                ),
                severity="critical",
                source=f"Ghana EML allergy safety / {RULE_VERSION}",
            )
        )

    if "amlodipine" in meds or "amlodipine" in notes_lower:
        if patient.conditions and any("hypertension" in c.lower() for c in patient.conditions):
            prompts.append(
                ClinicalPrompt(
                    rule_id="RULE-INFO-01",
                    title="Antihypertensive therapy noted",
                    rationale=(
                        "Amlodipine mentioned with hypertension on record. "
                        "Confirm adherence and recent blood pressure reading."
                    ),
                    severity="info",
                    source=f"Ghana STG hypertension theme / {RULE_VERSION}",
                )
            )

    # FHIR retrieval quality prompts
    if patient.status.value == "missing":
        prompts.append(
            ClinicalPrompt(
                rule_id="RULE-FHIR-01",
                title="Patient record not found on FHIR server",
                rationale=(
                    "A missing Patient resource is different from confirmed absence of clinical data. "
                    "Verify the synthetic patient identifier before interpreting empty history."
                ),
                severity="warning",
                source=f"Interoperability / {RULE_VERSION}",
            )
        )
    elif patient.status.value == "failed":
        prompts.append(
            ClinicalPrompt(
                rule_id="RULE-FHIR-02",
                title="FHIR retrieval failure",
                rationale=(
                    f"FHIR adapter could not retrieve patient data ({patient.detail}). "
                    "Do not treat this as a confirmed empty clinical history."
                ),
                severity="warning",
                source=f"Interoperability / {RULE_VERSION}",
            )
        )

    # Ensure deterministic ordering for demos/tests
    severity_rank = {"critical": 0, "alert": 1, "warning": 2, "info": 3}
    prompts.sort(key=lambda p: (severity_rank.get(p.severity, 9), p.rule_id))
    return prompts


def re_search_vitals(notes_lower: str) -> bool:
    return any(
        token in notes_lower
        for token in ("bp ", "blood pressure", "temp", "pulse", "spo2", "heart rate")
    )
