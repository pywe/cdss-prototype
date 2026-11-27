import { useMemo, useState } from 'react'
import type { AuditRecord, ConsultationResponse, ReviewActionType } from '../../types'
import { FormStep } from '../FormStep'

type Props = {
  result: ConsultationResponse
  audit: AuditRecord[]
  busyRuleId: string | null
  error: string | null
  onBack: () => void
  onContinue: () => void
  onReview: (input: {
    ruleId: string
    action: ReviewActionType
    modifiedText?: string
    clinicianNote?: string
  }) => Promise<void>
}

function severityClass(severity: string) {
  if (severity === 'critical') return 'critical'
  if (severity === 'warning' || severity === 'alert') return 'warning'
  return 'info'
}

function actionTone(action: ReviewActionType) {
  if (action === 'reject') return 'critical'
  if (action === 'modify') return 'warning'
  return 'ok'
}

export function SuggestionsStep({
  result,
  audit,
  busyRuleId,
  error,
  onBack,
  onContinue,
  onReview,
}: Props) {
  const [modifyRuleId, setModifyRuleId] = useState<string | null>(null)
  const [modifyText, setModifyText] = useState('')
  const [flash, setFlash] = useState<string | null>(null)

  const latestByRule = useMemo(() => {
    const map = new Map<string, AuditRecord>()
    for (const row of audit) {
      map.set(row.prompt_rule_id, row)
    }
    return map
  }, [audit])

  const openPrompts = useMemo(
    () => result.prompts.filter((prompt) => !latestByRule.has(prompt.rule_id)),
    [result.prompts, latestByRule],
  )

  const resolvedPrompts = useMemo(
    () =>
      result.prompts
        .map((prompt) => {
          const recorded = latestByRule.get(prompt.rule_id)
          return recorded ? { prompt, recorded } : null
        })
        .filter((row): row is { prompt: (typeof result.prompts)[number]; recorded: AuditRecord } =>
          Boolean(row),
        ),
    [result.prompts, latestByRule],
  )

  async function runReview(input: {
    ruleId: string
    action: ReviewActionType
    modifiedText?: string
    clinicianNote?: string
  }) {
    await onReview(input)
    setModifyRuleId(null)
    setModifyText('')
    setFlash(
      input.action === 'accept'
        ? `Accepted ${input.ruleId}. Moved to resolved.`
        : input.action === 'modify'
          ? `Modified ${input.ruleId}. Moved to resolved.`
          : `Rejected ${input.ruleId}. Moved to resolved.`,
    )
  }

  return (
    <FormStep
      title="Review suggestions"
      description="Accept, modify, or reject each advisory prompt. Resolved prompts leave the open list and appear in the audit trail."
      error={error}
      footer={
        <div className="form-footer-actions is-split">
          <button type="button" className="btn btn-ghost" onClick={onBack}>
            ← Back
          </button>
          <button type="button" className="btn btn-primary" onClick={onContinue}>
            Continue
          </button>
        </div>
      }
    >
      <div className="suggestions-layout">
        {flash ? <div className="status-banner">{flash}</div> : null}

        <div className="patient-hero compact">
          <div className="patient-line">
            <span className={`badge ${result.patient.status === 'ok' ? 'ok' : 'warning'}`}>
              FHIR {result.patient.status}
            </span>
            <strong>{result.patient.display_name || 'Unknown patient'}</strong>
            <span className="muted">
              {result.patient.gender || 'n/a'} · DOB {result.patient.birth_date || 'n/a'} ·{' '}
              {result.patient.patient_id}
            </span>
            <span className="badge info">{openPrompts.length} open</span>
            <span className="badge ok">{resolvedPrompts.length} resolved</span>
          </div>
          <div className="facts-row">
            <span>
              <em>Conditions</em> {result.patient.conditions.join(', ') || 'None'}
            </span>
            <span>
              <em>Allergies</em> {result.patient.allergies.join(', ') || 'None'}
            </span>
            <span>
              <em>Meds</em> {result.patient.medications.join(', ') || 'None'}
            </span>
            <span>
              <em>Negated</em> {result.extraction.negated_findings.join(', ') || 'None'}
            </span>
          </div>
        </div>

        <div className="result-block tight">
          <h3 className="section-title">Extracted fields</h3>
          <div className="chip-row">
            {result.extraction.entities.length === 0 ? (
              <span className="muted">No entities extracted</span>
            ) : (
              result.extraction.entities.map((entity, index) => (
                <span
                  key={`${entity.label}-${entity.start}-${index}`}
                  className={`chip${entity.negated ? ' negated' : ''}`}
                >
                  {entity.label}: {entity.text}
                  {entity.negated ? ' (negated)' : ''}
                </span>
              ))
            )}
          </div>
        </div>

        <div className="result-block tight">
          <h3 className="section-title">Open prompts ({openPrompts.length})</h3>
          {result.prompts.length === 0 ? (
            <p className="muted">No prompts generated for this note.</p>
          ) : openPrompts.length === 0 ? (
            <div className="notice">All prompts resolved. Continue to the audit trail.</div>
          ) : (
            openPrompts.map((prompt) => (
              <article
                key={prompt.rule_id}
                className={`prompt-card compact sev-${severityClass(prompt.severity)}`}
              >
                <div className="prompt-head">
                  <div className="prompt-copy">
                    <div className="prompt-title-row">
                      <h4>{prompt.title}</h4>
                      <span className={`badge ${severityClass(prompt.severity)}`}>
                        {prompt.rule_id} · {prompt.severity}
                      </span>
                    </div>
                    <p>{prompt.rationale}</p>
                    <p className="source">{prompt.source}</p>
                  </div>

                  {modifyRuleId === prompt.rule_id ? null : (
                    <div className="prompt-actions stacked">
                      <button
                        type="button"
                        className="btn btn-primary"
                        disabled={busyRuleId === prompt.rule_id}
                        onClick={() =>
                          void runReview({ ruleId: prompt.rule_id, action: 'accept' })
                        }
                      >
                        {busyRuleId === prompt.rule_id ? 'Saving…' : 'Accept'}
                      </button>
                      <button
                        type="button"
                        className="btn btn-secondary"
                        disabled={busyRuleId === prompt.rule_id}
                        onClick={() => {
                          setModifyRuleId(prompt.rule_id)
                          setModifyText(prompt.rationale)
                        }}
                      >
                        Modify
                      </button>
                      <button
                        type="button"
                        className="btn btn-danger"
                        disabled={busyRuleId === prompt.rule_id}
                        onClick={() =>
                          void runReview({
                            ruleId: prompt.rule_id,
                            action: 'reject',
                            clinicianNote: 'Not applicable for this teleconsult context',
                          })
                        }
                      >
                        Reject
                      </button>
                    </div>
                  )}
                </div>

                {modifyRuleId === prompt.rule_id ? (
                  <div className="modify-box">
                    <textarea
                      value={modifyText}
                      onChange={(event) => setModifyText(event.target.value)}
                      placeholder="Enter modified prompt text"
                    />
                    <div className="actions">
                      <button
                        type="button"
                        className="btn btn-ghost"
                        onClick={() => {
                          setModifyRuleId(null)
                          setModifyText('')
                        }}
                      >
                        Cancel
                      </button>
                      <button
                        type="button"
                        className="btn btn-primary"
                        disabled={busyRuleId === prompt.rule_id || !modifyText.trim()}
                        onClick={() =>
                          void runReview({
                            ruleId: prompt.rule_id,
                            action: 'modify',
                            modifiedText: modifyText.trim(),
                          })
                        }
                      >
                        Save modification
                      </button>
                    </div>
                  </div>
                ) : null}
              </article>
            ))
          )}
        </div>

        {resolvedPrompts.length > 0 ? (
          <div className="result-block tight">
            <h3 className="section-title">Resolved ({resolvedPrompts.length})</h3>
            <div className="resolved-list">
              {resolvedPrompts.map(({ prompt, recorded }) => (
                <div key={prompt.rule_id} className="resolved-row">
                  <span className={`badge ${actionTone(recorded.action)}`}>{recorded.action}</span>
                  <strong>{prompt.title}</strong>
                  <span className="muted">{prompt.rule_id}</span>
                </div>
              ))}
            </div>
          </div>
        ) : null}
      </div>
    </FormStep>
  )
}
