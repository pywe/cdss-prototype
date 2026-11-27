import { FormStep } from '../FormStep'
import { PATIENTS, VIGNETTES, formatBirthDate, patientAgeYears } from '../../data/vignettes'

type Props = {
  patientId: string
  notes: string
  activeVignette: string
  submitting: boolean
  error: string | null
  onNotesChange: (value: string) => void
  onLoadVignette: (key: string) => void
  onClearNotes: () => void
  onBack: () => void
  onContinue: () => void
}

export function NotesStep({
  patientId,
  notes,
  activeVignette,
  submitting,
  error,
  onNotesChange,
  onLoadVignette,
  onClearNotes,
  onBack,
  onContinue,
}: Props) {
  const patient = PATIENTS.find((item) => item.id === patientId)

  return (
    <FormStep
      title="Record consultation notes"
      description="Review or edit the telemedicine narrative, then continue to generate FHIR-backed suggestions."
      error={error}
      footer={
        <div className="form-footer-actions is-split">
          <button type="button" className="btn btn-ghost" onClick={onBack}>
            ← Back
          </button>
          <button
            type="button"
            className="btn btn-primary"
            disabled={submitting || !notes.trim()}
            onClick={onContinue}
          >
            {submitting ? 'Running support…' : 'Continue'}
          </button>
        </div>
      }
    >
      {patient ? (
        <div className="context-card" style={{ marginBottom: '0.7rem' }}>
          <div className="context-card-label">Active patient</div>
          <strong>{patient.name}</strong>
          <p className="muted">
            {patient.id} · {patient.gender} · {patientAgeYears(patient.birthDate)} yrs · DOB{' '}
            {formatBirthDate(patient.birthDate)}
          </p>
          <p className="muted">
            Conditions: {patient.conditions.join(', ') || 'none'} · Allergies:{' '}
            {patient.allergies.join(', ') || 'none'} · Meds:{' '}
            {patient.medications.join(', ') || 'none'}
          </p>
        </div>
      ) : (
        <div className="id-pill" style={{ marginBottom: '0.7rem' }}>
          Patient <code>{patientId}</code>
        </div>
      )}

      <div className="field">
        <label>Demo vignette</label>
        <div className="chip-row">
          <button
            type="button"
            className={`chip ghost${!notes.trim() ? ' active' : ''}`}
            onClick={onClearNotes}
          >
            Empty form
          </button>
          {Object.entries(VIGNETTES).map(([key, vignette]) => (
            <button
              key={key}
              type="button"
              className={`chip ghost${activeVignette === key ? ' active' : ''}`}
              onClick={() => onLoadVignette(key)}
            >
              {vignette.label}
            </button>
          ))}
        </div>
      </div>

      <div className="field">
        <label htmlFor="notes">Consultation notes</label>
        <textarea
          id="notes"
          name="notes"
          value={notes}
          onChange={(event) => onNotesChange(event.target.value)}
          placeholder="Enter consultation narrative"
          required
        />
      </div>

    </FormStep>
  )
}
