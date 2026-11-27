import type { AuditRecord, ConsultationResponse } from '../../types'
import { FormStep } from '../FormStep'

type Props = {
  result: ConsultationResponse
  audit: AuditRecord[]
  onBack: () => void
  onStartOver: () => void
}

export function AuditStep({ result, audit, onBack, onStartOver }: Props) {
  const promptByRule = new Map(result.prompts.map((prompt) => [prompt.rule_id, prompt]))

  return (
    <FormStep
      title="Audit and complete"
      description="Review the saved clinician actions for this synthetic consultation. This closes the decision-support journey."
      footer={
        <div className="form-footer-actions is-split">
          <button type="button" className="btn btn-ghost" onClick={onBack}>
            ← Back
          </button>
          <button type="button" className="btn btn-primary" onClick={onStartOver}>
            Start another consult
          </button>
        </div>
      }
    >
      <div className="context-card">
        <div className="context-card-label">Consultation summary</div>
        <strong>{result.patient.display_name || result.patient.patient_id}</strong>
        <p className="muted">
          ID {result.consultation_id}. {result.prompts.length}{' '}
          {result.prompts.length === 1 ? 'prompt' : 'prompts'} generated. {audit.length}{' '}
          {audit.length === 1 ? 'review action' : 'review actions'} recorded.
        </p>
      </div>

      <div className="result-block">
        <h3 className="section-title">Audit trail</h3>
        {audit.length === 0 ? (
          <div className="notice">
            No accept, modify, or reject actions yet. Go back to Suggestions if you want to record
            clinician decisions before finishing.
          </div>
        ) : (
          <div className="audit-list">
            {audit.map((row) => {
              const prompt = promptByRule.get(row.prompt_rule_id)
              return (
                <div key={row.id} className="audit-row">
                  <div className="audit-row-top">
                    <span
                      className={`badge ${
                        row.action === 'reject'
                          ? 'critical'
                          : row.action === 'modify'
                            ? 'warning'
                            : 'ok'
                      }`}
                    >
                      {row.action}
                    </span>
                    <strong>{prompt?.title || row.prompt_rule_id}</strong>
                    <span className="muted">{row.prompt_rule_id}</span>
                  </div>
                  {prompt?.rationale ? <p className="audit-rationale">{prompt.rationale}</p> : null}
                  <p className="muted">
                    {new Date(row.timestamp).toLocaleString()}
                    {row.modified_text ? ` · Modified: ${row.modified_text}` : ''}
                    {row.clinician_note ? ` · Note: ${row.clinician_note}` : ''}
                  </p>
                </div>
              )
            })}
          </div>
        )}
      </div>

      <div className="result-block">
        <h3 className="section-title">Raw audit JSON</h3>
        <pre className="audit-box">{JSON.stringify(audit, null, 2)}</pre>
      </div>
    </FormStep>
  )
}
