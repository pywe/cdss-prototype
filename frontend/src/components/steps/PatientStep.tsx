import { FormStep } from '../FormStep'
import { PATIENTS, formatBirthDate, patientAgeYears } from '../../data/vignettes'
import type { SyntheticPatientOption } from '../../types'

type Props = {
  patientId: string
  error: string | null
  onPatientIdChange: (value: string) => void
  onContinue: () => void
}

function ListOrNone({ items, empty }: { items: string[]; empty: string }) {
  if (items.length === 0) return <span className="muted">{empty}</span>
  return (
    <div className="chip-row">
      {items.map((item) => (
        <span key={item} className="chip">
          {item}
        </span>
      ))}
    </div>
  )
}

function PatientCard({
  patient,
  active,
  onSelect,
}: {
  patient: SyntheticPatientOption
  active: boolean
  onSelect: () => void
}) {
  const age = patientAgeYears(patient.birthDate)
  const initial = patient.givenName.slice(0, 1).toUpperCase()

  return (
    <button
      type="button"
      className={`patient-card${active ? ' active' : ''}`}
      onClick={onSelect}
      aria-pressed={active}
    >
      <div className="patient-card-top">
        <div className="patient-avatar" aria-hidden>
          {initial}
        </div>
        <div className="patient-card-identity">
          <div className="patient-card-title-row">
            <strong>{patient.name}</strong>
            <span className={`check${active ? ' on' : ''}`} aria-hidden />
          </div>
          <div className="patient-card-meta">
            <span className="badge info">{patient.id}</span>
            <span className="muted">
              {patient.gender} · {age} yrs · DOB {formatBirthDate(patient.birthDate)}
            </span>
          </div>
          <p className="patient-card-summary">{patient.summary}</p>
        </div>
      </div>

      <div className="patient-card-grid">
        <div>
          <span className="patient-field-label">Encounter</span>
          <strong>{patient.encounterType}</strong>
        </div>
        <div>
          <span className="patient-field-label">Conditions</span>
          <ListOrNone items={patient.conditions} empty="None on record" />
        </div>
        <div>
          <span className="patient-field-label">Allergies</span>
          <ListOrNone items={patient.allergies} empty="None on record" />
        </div>
        <div>
          <span className="patient-field-label">Medications</span>
          <ListOrNone items={patient.medications} empty="None on record" />
        </div>
      </div>
    </button>
  )
}

export function PatientStep({ patientId, error, onPatientIdChange, onContinue }: Props) {
  const selected = PATIENTS.find((p) => p.id === patientId)

  return (
    <FormStep
      title="Confirm patient"
      description="Review the full synthetic chart summary before deciding. Demographics and FHIR-linked clinical facts are shown so the consult journey starts with clear context."
      error={error}
      footer={
        <div className="form-footer-actions">
          <span className="muted">
            {selected
              ? `Continue with ${selected.name} (${selected.id})`
              : 'Select a patient to continue'}
          </span>
          <button
            type="button"
            className="btn btn-primary"
            disabled={!patientId.trim()}
            onClick={onContinue}
          >
            Continue
          </button>
        </div>
      }
    >
      <div className="field">
        <label>Synthetic patients</label>
        <div className="patient-card-list" role="group" aria-label="Synthetic patients">
          {PATIENTS.map((patient) => (
            <PatientCard
              key={patient.id}
              patient={patient}
              active={patientId === patient.id}
              onSelect={() => onPatientIdChange(patient.id)}
            />
          ))}
        </div>
      </div>

      {selected ? (
        <div className="context-card patient-detail-card">
          <div className="context-card-label">Selected chart preview</div>
          <div className="patient-detail-head">
            <div className="patient-avatar large" aria-hidden>
              {selected.givenName.slice(0, 1).toUpperCase()}
            </div>
            <div>
              <strong>{selected.name}</strong>
              <p className="muted">
                FHIR Patient/{selected.id} · {selected.gender} · {patientAgeYears(selected.birthDate)}{' '}
                years · born {formatBirthDate(selected.birthDate)}
              </p>
              <p className="muted">{selected.encounterType}</p>
            </div>
          </div>
          <div className="meta-grid patient-detail-grid">
            <div className="meta-card">
              <span>Conditions</span>
              <strong>
                {selected.conditions.length ? selected.conditions.join(', ') : 'None on record'}
              </strong>
            </div>
            <div className="meta-card">
              <span>Allergies</span>
              <strong>
                {selected.allergies.length ? selected.allergies.join(', ') : 'None on record'}
              </strong>
            </div>
            <div className="meta-card">
              <span>Medications</span>
              <strong>
                {selected.medications.length ? selected.medications.join(', ') : 'None on record'}
              </strong>
            </div>
            <div className="meta-card">
              <span>Next step</span>
              <strong>Record consultation notes, then run decision support</strong>
            </div>
          </div>
        </div>
      ) : null}
    </FormStep>
  )
}
