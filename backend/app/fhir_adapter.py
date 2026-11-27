"""FHIR adapter for resource retrieval and validation.

Defaults to the embedded in-process FHIR R4 store (no Docker).
Set FHIR_BASE_URL to an HTTP endpoint (for example a HAPI server) to use remote mode.
"""

from __future__ import annotations

import os
from typing import Any, Optional

import httpx

from .fhir_store import FhirStore, get_fhir_store
from .models import FhirFetchStatus, FhirPatientSummary

# Default: embedded store. Override with e.g. http://localhost:8080/fhir for HAPI.
DEFAULT_FHIR_BASE = os.getenv("FHIR_BASE_URL", "embedded")


class FhirAdapter:
    """Requests Patient and related resources; distinguishes missing, empty, and failed."""

    def __init__(
        self,
        base_url: str = DEFAULT_FHIR_BASE,
        timeout: float = 10.0,
        store: Optional[FhirStore] = None,
    ) -> None:
        self.base_url = (base_url or "embedded").rstrip("/")
        self.timeout = timeout
        self._store = store

    @property
    def uses_embedded(self) -> bool:
        return self.base_url in {"", "embedded", "local", "inprocess"}

    def _store_or_default(self) -> FhirStore:
        return self._store or get_fhir_store()

    def _client(self) -> httpx.Client:
        return httpx.Client(base_url=self.base_url, timeout=self.timeout)

    def get_patient_bundle(self, patient_id: str) -> FhirPatientSummary:
        patient_id = patient_id.strip()
        if not patient_id:
            return FhirPatientSummary(
                status=FhirFetchStatus.FAILED,
                patient_id=patient_id,
                detail="Patient identifier is required.",
            )

        if self.uses_embedded:
            return self._from_store(patient_id)
        return self._from_http(patient_id)

    def _from_store(self, patient_id: str) -> FhirPatientSummary:
        store = self._store_or_default()
        resource = store.get("Patient", patient_id)
        if resource is None:
            return FhirPatientSummary(
                status=FhirFetchStatus.MISSING,
                patient_id=patient_id,
                detail="No Patient resource found for this identifier.",
            )
        return self._summarise(patient_id, resource, store=store)

    def _from_http(self, patient_id: str) -> FhirPatientSummary:
        try:
            with self._client() as client:
                response = client.get(f"/Patient/{patient_id}")
        except httpx.HTTPError as exc:
            return FhirPatientSummary(
                status=FhirFetchStatus.FAILED,
                patient_id=patient_id,
                detail=f"FHIR request failed: {exc}",
            )

        if response.status_code == 404:
            return FhirPatientSummary(
                status=FhirFetchStatus.MISSING,
                patient_id=patient_id,
                detail="No Patient resource found for this identifier.",
            )

        if response.status_code >= 400:
            return FhirPatientSummary(
                status=FhirFetchStatus.FAILED,
                patient_id=patient_id,
                detail=f"FHIR server returned HTTP {response.status_code}.",
            )

        try:
            resource = response.json()
        except ValueError:
            return FhirPatientSummary(
                status=FhirFetchStatus.FAILED,
                patient_id=patient_id,
                detail="FHIR response was not valid JSON.",
            )

        if resource.get("resourceType") != "Patient":
            return FhirPatientSummary(
                status=FhirFetchStatus.FAILED,
                patient_id=patient_id,
                detail="Unexpected resourceType; expected Patient.",
            )

        resource_id = resource.get("id")
        if resource_id and resource_id != patient_id:
            return FhirPatientSummary(
                status=FhirFetchStatus.FAILED,
                patient_id=patient_id,
                detail=f"Patient id mismatch: requested {patient_id}, got {resource_id}.",
            )

        conditions = self._search_display_http(patient_id, "Condition", "code")
        allergies = self._search_display_http(patient_id, "AllergyIntolerance", "code")
        medications = self._search_display_http(
            patient_id, "MedicationStatement", "medicationCodeableConcept"
        )
        return self._build_summary(patient_id, resource, conditions, allergies, medications)

    def _summarise(
        self,
        patient_id: str,
        resource: dict[str, Any],
        store: FhirStore,
    ) -> FhirPatientSummary:
        conditions = [
            self._codeable_display(item.get("code")) or ""
            for item in store.search_by_patient("Condition", patient_id)
        ]
        allergies = [
            self._codeable_display(item.get("code")) or ""
            for item in store.search_by_patient("AllergyIntolerance", patient_id)
        ]
        medications = [
            self._codeable_display(item.get("medicationCodeableConcept")) or ""
            for item in store.search_by_patient("MedicationStatement", patient_id)
        ]
        conditions = [c for c in conditions if c]
        allergies = [a for a in allergies if a]
        medications = [m for m in medications if m]
        return self._build_summary(patient_id, resource, conditions, allergies, medications)

    def _build_summary(
        self,
        patient_id: str,
        resource: dict[str, Any],
        conditions: list[str],
        allergies: list[str],
        medications: list[str],
    ) -> FhirPatientSummary:
        display_name = self._patient_name(resource)
        gender = resource.get("gender")
        birth_date = resource.get("birthDate")
        has_clinical = bool(conditions or allergies or medications)
        status = FhirFetchStatus.OK if (display_name or has_clinical) else FhirFetchStatus.EMPTY
        return FhirPatientSummary(
            status=status,
            patient_id=patient_id,
            display_name=display_name,
            gender=gender,
            birth_date=birth_date,
            conditions=conditions,
            allergies=allergies,
            medications=medications,
            detail=None if status == FhirFetchStatus.OK else "Patient found but no linked clinical resources.",
            raw_resource=resource,
        )

    def _search_display_http(self, patient_id: str, resource_type: str, code_field: str) -> list[str]:
        try:
            with self._client() as client:
                response = client.get(
                    f"/{resource_type}",
                    params={"patient": patient_id, "_count": 20},
                )
        except httpx.HTTPError:
            return []

        if response.status_code != 200:
            return []

        try:
            bundle = response.json()
        except ValueError:
            return []

        displays: list[str] = []
        for entry in bundle.get("entry", []) or []:
            resource = entry.get("resource") or {}
            if not self._patient_reference_ok(resource, patient_id):
                continue
            label = self._codeable_display(resource.get(code_field))
            if label:
                displays.append(label)
        return displays

    @staticmethod
    def _patient_reference_ok(resource: dict[str, Any], patient_id: str) -> bool:
        subject = resource.get("patient") or resource.get("subject") or {}
        ref = subject.get("reference") if isinstance(subject, dict) else None
        if not ref:
            return True
        return ref.endswith(f"Patient/{patient_id}") or ref == patient_id

    @staticmethod
    def _patient_name(resource: dict[str, Any]) -> Optional[str]:
        names = resource.get("name") or []
        if not names:
            return None
        name = names[0]
        if name.get("text"):
            return name["text"]
        given = " ".join(name.get("given") or [])
        family = name.get("family") or ""
        combined = f"{given} {family}".strip()
        return combined or None

    @staticmethod
    def _codeable_display(value: Any) -> Optional[str]:
        if not isinstance(value, dict):
            return None
        if value.get("text"):
            return value["text"]
        coding = value.get("coding") or []
        if coding:
            return coding[0].get("display") or coding[0].get("code")
        return None
