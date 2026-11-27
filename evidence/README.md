# Chapter 4 evidence captures

Generated from the running local prototype (embedded FHIR; no Docker required).

## UI screenshots and diagrams

See [`screenshots/chapter4/`](screenshots/chapter4/) for Figs **4.1–4.14** (architecture, UML, UI walkthrough, FHIR HTTP, pytest, audit).

Editable Mermaid sources for 4.1–4.4: [`diagrams/`](diagrams/).

## Code listings 4.1–4.7

See [`listings/`](listings/) for paste-ready excerpts (`listing_4_1_interface.ts` … `listing_4_7_review_audit.py`).

## JSON / text artefacts

| File | Chapter 4 use |
|------|----------------|
| `consultation_response.json` | Structured API response (NLP + rules + FHIR summary) |
| `fhir_patient_syn001.txt` | FHIR Patient retrieval |
| `fhir_request_response.txt` | Fig 4.11 raw HTTP request/response with status |
| `audit_trail.json` / `review_*.json` | Accept / modify / reject audit records |
| `pytest_output.txt` | Technical test results (13 passed) |
| `demo_ids.txt` | Consultation id for the red-flag demo |

## Reproduce

```bash
cd Awuku/cdss-prototype/backend && ./run.sh
# another terminal
cd Awuku/cdss-prototype/frontend && ./run.sh
cd Awuku/cdss-prototype/backend && ./test.sh
```
