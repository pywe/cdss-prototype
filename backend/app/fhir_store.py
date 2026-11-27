"""In-process FHIR R4 resource store seeded from synthetic JSON (no Docker required)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Optional

SEED_PATH = Path(__file__).resolve().parents[2] / "data" / "seed_fhir.json"


class FhirStore:
    """Minimal Patient / Condition / AllergyIntolerance / MedicationStatement store."""

    def __init__(self, seed_path: Path = SEED_PATH) -> None:
        self.seed_path = seed_path
        self.resources: dict[str, dict[str, dict[str, Any]]] = {
            "Patient": {},
            "Condition": {},
            "AllergyIntolerance": {},
            "MedicationStatement": {},
        }
        self.reload()

    def reload(self) -> None:
        for key in self.resources:
            self.resources[key] = {}
        if not self.seed_path.exists():
            return
        payload = json.loads(self.seed_path.read_text())
        for patient in payload.get("patients", []):
            self._put(patient["resource"])
            for resource in patient.get("conditions", []):
                self._put(resource)
            for resource in patient.get("allergies", []):
                self._put(resource)
            for resource in patient.get("medications", []):
                self._put(resource)

    def _put(self, resource: dict[str, Any]) -> None:
        rtype = resource["resourceType"]
        rid = resource["id"]
        if rtype not in self.resources:
            self.resources[rtype] = {}
        self.resources[rtype][rid] = resource

    def get(self, resource_type: str, resource_id: str) -> Optional[dict[str, Any]]:
        return self.resources.get(resource_type, {}).get(resource_id)

    def search_by_patient(self, resource_type: str, patient_id: str) -> list[dict[str, Any]]:
        matches: list[dict[str, Any]] = []
        for resource in self.resources.get(resource_type, {}).values():
            subject = resource.get("patient") or resource.get("subject") or {}
            ref = subject.get("reference") if isinstance(subject, dict) else ""
            if ref in {f"Patient/{patient_id}", patient_id}:
                matches.append(resource)
        return matches

    def capability_statement(self) -> dict[str, Any]:
        return {
            "resourceType": "CapabilityStatement",
            "status": "active",
            "fhirVersion": "4.0.1",
            "format": ["json"],
            "software": {"name": "Awuku embedded FHIR R4 store", "version": "0.1.0"},
            "rest": [
                {
                    "mode": "server",
                    "resource": [
                        {"type": t, "interaction": [{"code": "read"}, {"code": "search-type"}]}
                        for t in self.resources
                    ],
                }
            ],
        }


_store: Optional[FhirStore] = None


def get_fhir_store() -> FhirStore:
    global _store
    if _store is None:
        _store = FhirStore()
    return _store
