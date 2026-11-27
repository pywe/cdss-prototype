"""Clinical text extraction with entity recognition and negation handling."""

from __future__ import annotations

import re
from dataclasses import dataclass

from .models import ClinicalExtraction, ExtractedEntity

# Pattern lexicon for a transparent, inspectable prototype (no commercial LLM).
SYMPTOM_TERMS = [
    "fever",
    "headache",
    "cough",
    "chest pain",
    "shortness of breath",
    "dyspnoea",
    "dyspnea",
    "vomiting",
    "diarrhoea",
    "diarrhea",
    "abdominal pain",
    "dizziness",
    "weakness",
    "rash",
    "sore throat",
    "chills",
    "night sweats",
    "joint pain",
    "palpitations",
]

MEDICATION_TERMS = [
    "amlodipine",
    "metformin",
    "paracetamol",
    "acetaminophen",
    "ibuprofen",
    "amoxicillin",
    "artemether",
    "lumefantrine",
    "coartem",
    "insulin",
    "losartan",
    "atorvastatin",
    "salbutamol",
    "ciprofloxacin",
]

ALLERGY_TERMS = [
    "penicillin",
    "sulfa",
    "sulphonamide",
    "sulfonamide",
    "aspirin",
    "latex",
    "peanut",
]

VITAL_TERMS = [
    "blood pressure",
    "bp",
    "temperature",
    "pulse",
    "heart rate",
    "respiratory rate",
    "spo2",
    "oxygen saturation",
    "weight",
    "bmi",
]

DURATION_PATTERN = re.compile(
    r"\b(?:for|since|over)\s+"
    r"((?:\d+|one|two|three|four|five|six|seven|eight|nine|ten)\s*"
    r"(?:day|days|week|weeks|month|months|hour|hours))\b",
    re.IGNORECASE,
)

NEGATION_CUES = [
    "no",
    "not",
    "denies",
    "denied",
    "without",
    "negative for",
    "absent",
    "never",
]


@dataclass
class _Span:
    text: str
    label: str
    start: int
    end: int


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

    # Prefer longer overlapping spans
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

    # Allergy phrasing: "allergic to X"
    for match in re.finditer(r"allergic to\s+([a-zA-Z\-]+)", lower):
        allergen = match.group(1)
        if allergen not in allergies:
            allergies.append(allergen)
            entities.append(
                ExtractedEntity(
                    text=text[match.start(1) : match.end(1)],
                    label="ALLERGY",
                    negated=False,
                    start=match.start(1),
                    end=match.end(1),
                )
            )

    return ClinicalExtraction(
        entities=entities,
        symptoms=sorted(set(symptoms)),
        medications=sorted(set(medications)),
        allergies=sorted(set(allergies)),
        negated_findings=sorted(set(negated_findings)),
        durations=durations,
        vitals_mentioned=sorted(set(vitals_mentioned)),
    )


def _dedupe_overlaps(spans: list[_Span]) -> list[_Span]:
    ordered = sorted(spans, key=lambda s: (s.start, -(s.end - s.start)))
    kept: list[_Span] = []
    occupied: list[tuple[int, int]] = []
    for span in ordered:
        if any(not (span.end <= a or span.start >= b) for a, b in occupied):
            continue
        kept.append(span)
        occupied.append((span.start, span.end))
    return sorted(kept, key=lambda s: s.start)


def _is_negated(lower_text: str, start: int, window: int = 40) -> bool:
    left = lower_text[max(0, start - window) : start]
    # Sentence-ish boundary: only look at text after last punctuation in window
    for sep in (".", ";", "!", "?", "\n"):
        idx = left.rfind(sep)
        if idx != -1:
            left = left[idx + 1 :]
    left = left.strip().lower()
    for cue in NEGATION_CUES:
        if re.search(rf"\b{re.escape(cue)}\b", left):
            return True
    return False
