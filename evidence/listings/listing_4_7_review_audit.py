# Listing 4.7 — Review-action handler and audit recording (accept / modify / reject)
# Source: backend/app/main.py and backend/app/audit.py (excerpts)

@app.post("/reviews", response_model=AuditRecord)
def record_review_action(payload: ReviewActionRequest) -> AuditRecord:
    """Accept, modify, or reject a prompt and persist an audit record."""
    consultation = _CONSULTATIONS.get(payload.consultation_id)
    if consultation:
        known_rules = {p.rule_id for p in consultation.prompts}
        if payload.prompt_rule_id not in known_rules:
            raise HTTPException(
                status_code=400,
                detail="Unknown prompt_rule_id for this consultation",
            )
    elif not payload.consultation_id.strip():
        raise HTTPException(status_code=404, detail="Consultation not found")

    if payload.action.value == "modify" and not (payload.modified_text or "").strip():
        raise HTTPException(
            status_code=400,
            detail="modified_text is required for modify actions",
        )

    return get_audit_store().record(payload)


def record(self, request: ReviewActionRequest) -> AuditRecord:
    ts = datetime.now(timezone.utc).isoformat()
    with self._connect() as conn:
        cur = conn.execute(
            """
            INSERT INTO audit_actions
                (consultation_id, prompt_rule_id, action, modified_text,
                 clinician_note, timestamp)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                request.consultation_id,
                request.prompt_rule_id,
                request.action.value,  # accept | modify | reject
                request.modified_text,
                request.clinician_note,
                ts,
            ),
        )
        conn.commit()
        row_id = int(cur.lastrowid)
    return AuditRecord(
        id=row_id,
        consultation_id=request.consultation_id,
        prompt_rule_id=request.prompt_rule_id,
        action=request.action,
        modified_text=request.modified_text,
        clinician_note=request.clinician_note,
        timestamp=datetime.fromisoformat(ts),
    )
