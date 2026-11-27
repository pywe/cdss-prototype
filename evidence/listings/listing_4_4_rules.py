# Listing 4.4 — Clinical rules: missing-information check, safety check, prompt with
# rule identifier and rationale. Source: backend/app/rules.py (excerpt)

RULE_VERSION = "stg-prototype-1.0"


def evaluate_rules(
    extraction: ClinicalExtraction,
    patient: FhirPatientSummary,
    notes: str,
) -> list[ClinicalPrompt]:
    """Generate advisory prompts with rule identifiers and rationale."""
    prompts: list[ClinicalPrompt] = []
    notes_lower = (notes or "").lower()

    # Missing-information check
    if not extraction.vitals_mentioned and not re_search_vitals(notes_lower):
        prompts.append(
            ClinicalPrompt(
                rule_id="RULE-MISS-01",
                title="Missing vital signs",
                rationale=(
                    "No blood pressure, temperature, pulse, or SpO2 mentioned. "
                    "Ghana STG telemedicine-style assessment typically records key vitals "
                    "before treatment decisions."
                ),
                severity="warning",
                source=f"Ghana STG assessment theme / {RULE_VERSION}",
            )
        )

    # Predefined safety check (escalation red flags)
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

    return prompts
