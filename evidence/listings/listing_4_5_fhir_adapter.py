# Listing 4.5 — FHIR adapter: endpoint configuration, resource retrieval, validation,
# patient-reference checks and error handling. Source: backend/app/fhir_adapter.py (excerpt)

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

        resource = response.json()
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

    @staticmethod
    def _patient_reference_ok(resource: dict[str, Any], patient_id: str) -> bool:
        subject = resource.get("patient") or resource.get("subject") or {}
        ref = subject.get("reference") if isinstance(subject, dict) else None
        if not ref:
            return True
        return ref.endswith(f"Patient/{patient_id}") or ref == patient_id
