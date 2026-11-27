# Code listings 4.1–4.7

Paste-ready excerpts from the running CDSS prototype. Each file matches a Chapter 4 placeholder.

| Listing | File | Source modules |
|---------|------|----------------|
| 4.1 Interface submit + error handling | `listing_4_1_interface.ts` | `frontend/src/api.ts`, `ConsultationPage.tsx` |
| 4.2 FastAPI request model + endpoint | `listing_4_2_fastapi_endpoint.py` | `models.py`, `main.py` |
| 4.3 NLP extraction + negation | `listing_4_3_nlp.py` | `nlp.py` |
| 4.4 Clinical rules (missing + safety) | `listing_4_4_rules.py` | `rules.py` |
| 4.5 FHIR adapter retrieval + validation | `listing_4_5_fhir_adapter.py` | `fhir_adapter.py` |
| 4.6 pytest assertions | `listing_4_6_pytest.py` | `tests/test_*.py` |
| 4.7 Review handler + audit persist | `listing_4_7_review_audit.py` | `main.py`, `audit.py` |

## Suggested Word captions

- **Listing 4.1:** Clinician interface code for collecting the patient identifier and consultation notes, submitting the request to FastAPI, and handling the response or error.
- **Listing 4.2:** FastAPI request model and consultation endpoint showing validation, FHIR adapter invocation, decision-engine call and structured response.
- **Listing 4.3:** NLP extraction function showing entity recognition, negation handling and structured output.
- **Listing 4.4:** Clinical rules function showing a missing-information check, a predefined safety check and generation of a prompt with its rule identifier and rationale.
- **Listing 4.5:** FHIR adapter code showing the configured server endpoint, resource retrieval, response validation, patient-reference checks and error handling.
- **Listing 4.6:** pytest assertions for clinical extraction, missing-information rules and API/FHIR behaviour.
- **Listing 4.7:** Review-action handler and audit-recording code showing acceptance, modification and rejection of prompts.

Excerpts are trimmed for thesis length but keep the real logic from the prototype. Full files remain in `Awuku/cdss-prototype/`.
