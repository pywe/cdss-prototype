# Awuku CDSS Prototype

Thin, inspectable clinical decision-support prototype for Chapter 4 thesis evidence.

Stack: **React + Vite UI** · **FastAPI** · **pattern NLP with negation** · **STG-inspired rules** · **embedded FHIR R4 store** · **accept/modify/reject audit**. No commercial LLM APIs.

## Quick start (no Docker)

Terminal 1 (API):

```bash
cd backend
./run.sh
```

Terminal 2 (UI):

```bash
cd frontend
chmod +x run.sh
./run.sh
```

Open:

- Clinician UI (Vite, branded as CDSS): http://127.0.0.1:5173/
- FastAPI docs: http://127.0.0.1:8000/docs
- FHIR Patient: http://127.0.0.1:8000/fhir/Patient/syn-001
- Production UI via API (after `npm run build`): http://127.0.0.1:8000/

## Tests

```bash
cd backend
./test.sh
```

## Synthetic patients

| ID | Notes |
|----|--------|
| `syn-001` | Ama Mensah — hypertension, penicillin allergy, amlodipine |
| `syn-002` | Kojo Owusu — demographics only |
| `syn-003` | Efua Addo — type 2 diabetes, metformin |

Vignettes are available as chips in the React UI and as text files under `data/vignettes/`.

## Chapter 4 screenshot checklist

1. Empty consultation form (Fig 4.5)
2. Populated form with vignette (Fig 4.6)
3. FastAPI `/docs` (Fig 4.7)
4. Extraction chips including negation (Fig 4.8)
5. Prompt with rule id + rationale (Fig 4.9)
6. FHIR Patient JSON (Fig 4.10)
7. FHIR GET via curl/Postman (Fig 4.11)
8. `./test.sh` output (Fig 4.12)
9. End-to-end consultation results (Fig 4.13)
10. Accept/modify/reject + audit (Fig 4.14)

Code listings come from `frontend/src/*` and `backend/app/*`.
