# Listing 4.3 — NLP extraction with entity recognition, negation, and structured output
# Source: backend/app/nlp.py (excerpt)

def extract_clinical_entities(notes: str) -> ClinicalExtraction:
    """Extract symptoms, medications, allergies, durations and mark negated findings."""
    text = notes or ""
    lower = text.lower()
    spans: list[_Span] = []

    for label, terms in (
        ("SYMPTOM", SYMPTOM_TERMS),
        ("MEDICATION", MEDICATION_TERMS),
        ("ALLERGY", ALLERGY_TERMS),
        ("VITAL", VITAL_TERMS),
    ):
        for term in terms:
            for match in re.finditer(rf"\b{re.escape(term)}\b", lower):
                spans.append(
                    _Span(
                        text=text[match.start() : match.end()],
                        label=label,
                        start=match.start(),
                        end=match.end(),
                    )
                )

    spans = _dedupe_overlaps(spans)

    entities: list[ExtractedEntity] = []
    symptoms: list[str] = []
    medications: list[str] = []
    allergies: list[str] = []
    negated_findings: list[str] = []
    vitals_mentioned: list[str] = []

    for span in spans:
        negated = _is_negated(lower, span.start)
        entity = ExtractedEntity(
            text=span.text,
            label=span.label,
            negated=negated,
            start=span.start,
            end=span.end,
        )
        entities.append(entity)
        token = span.text.lower()
        if span.label == "SYMPTOM":
            if negated:
                negated_findings.append(token)
            else:
                symptoms.append(token)
        elif span.label == "MEDICATION":
            medications.append(token)
        elif span.label == "ALLERGY":
            allergies.append(token)
        elif span.label == "VITAL":
            vitals_mentioned.append(token)

    durations = [m.group(1).strip().lower() for m in DURATION_PATTERN.finditer(text)]

    return ClinicalExtraction(
        entities=entities,
        symptoms=sorted(set(symptoms)),
        medications=sorted(set(medications)),
        allergies=sorted(set(allergies)),
        negated_findings=sorted(set(negated_findings)),
        durations=durations,
        vitals_mentioned=sorted(set(vitals_mentioned)),
    )


def _is_negated(lower_text: str, start: int, window: int = 40) -> bool:
    left = lower_text[max(0, start - window) : start]
    for sep in (".", ";", "!", "?", "\n"):
        idx = left.rfind(sep)
        if idx != -1:
            left = left[idx + 1 :]
    left = left.strip().lower()
    for cue in NEGATION_CUES:  # e.g. "no", "denies", "without"
        if re.search(rf"\b{re.escape(cue)}\b", left):
            return True
    return False
