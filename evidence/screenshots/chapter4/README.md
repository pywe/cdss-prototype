# Chapter 4 screenshot and diagram set

Captured from the live local prototype using the **Red-flag chest pain** vignette for Ama Mensah (`syn-001`), plus rendered architecture diagrams.

## Mapping to draft figures

| File | Draft figure / use |
|------|--------------------|
| `fig-4-1-architecture.png` | Fig 4.1 system architecture (editable: `../../diagrams/fig-4-1-architecture.mmd`) |
| `fig-4-2-usecase.png` | Fig 4.2 use case diagram |
| `fig-4-3-dataflow.png` | Fig 4.3 data-flow diagram |
| `fig-4-4-sequence.png` | Fig 4.4 sequence diagram |
| `fig-4-5-patient-select.png` | Patient selection / chart context |
| `fig-4-5-consultation-empty.png` | Fig 4.5 empty consultation form |
| `fig-4-6-consultation-filled.png` | Fig 4.6 completed consultation input |
| `fig-4-7-fastapi-docs.png` | Fig 4.7 FastAPI `/docs` |
| `fig-4-8-9-suggestions-open.png` | Fig 4.8 NLP extraction + Fig 4.9 prompts with Accept/Modify/Reject |
| `fig-4-10-fhir-patient.png` | Fig 4.10 FHIR Patient `syn-001` |
| `fig-4-11-fhir-http.png` | Fig 4.11 request + HTTP 200 + FHIR JSON |
| `fig-4-12-pytest.png` | Fig 4.12 pytest results (13 passed) |
| `fig-4-13-all-resolved.png` | Fig 4.13 demo walkthrough after accept + modify + reject |
| `fig-4-14-modify-control.png` | Fig 4.14 modify control in use |
| `fig-4-14-audit-trail.png` | Fig 4.14 saved audit trail + raw JSON |

## Clinician review sequence used

1. **Accept** `RULE-SAFE-03` (Possible escalation red flag)
2. **Modify** `RULE-INFO-01` (Antihypertensive therapy noted)
3. **Reject** `RULE-SAFE-02` (Fever negated in note)

Matching JSON artefacts are in `../../` (`consultation_response.json`, `review_*.json`, `audit_trail.json`, `fhir_request_response.txt`).
Code listings 4.1–4.7 are in `../../listings/`.
