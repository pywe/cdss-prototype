import { useState } from 'react'
import { createConsultation, listReviews, recordReview } from '../api'
import { AuditStep } from '../components/steps/AuditStep'
import { NotesStep } from '../components/steps/NotesStep'
import { PatientStep } from '../components/steps/PatientStep'
import { SuggestionsStep } from '../components/steps/SuggestionsStep'
import { VIGNETTES, defaultVignetteKeyForPatient, notesForPatient } from '../data/vignettes'
import type { AuditRecord, ConsultationResponse, ReviewActionType } from '../types'

export function ConsultationPage() {
  const [step, setStep] = useState(1)
  const [patientId, setPatientId] = useState('syn-001')
  const [notes, setNotes] = useState(() => notesForPatient('syn-001'))
  const [activeVignette, setActiveVignette] = useState<string>(() =>
    defaultVignetteKeyForPatient('syn-001'),
  )
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [result, setResult] = useState<ConsultationResponse | null>(null)
  const [audit, setAudit] = useState<AuditRecord[]>([])
  const [busyRuleId, setBusyRuleId] = useState<string | null>(null)

  function goTo(next: number) {
    setError(null)
    setStep(next)
  }

  function continueToNotes() {
    if (!notes.trim()) {
      const key = defaultVignetteKeyForPatient(patientId)
      setActiveVignette(key)
      setNotes(notesForPatient(patientId))
    }
    goTo(2)
  }

  async function runDecisionSupport() {
    setSubmitting(true)
    setError(null)
    try {
      const data = await createConsultation(patientId.trim(), notes.trim())
      setResult(data)
      setAudit(await listReviews(data.consultation_id))
      goTo(3)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Submission failed')
    } finally {
      setSubmitting(false)
    }
  }

  function handleLoadVignette(key: string) {
    const vignette = VIGNETTES[key]
    if (!vignette) return
    setPatientId(vignette.patientId)
    setNotes(vignette.notes)
    setActiveVignette(key)
    setError(null)
  }

  function handlePatientChange(nextPatientId: string) {
    setPatientId(nextPatientId)
    const key = defaultVignetteKeyForPatient(nextPatientId)
    setActiveVignette(key)
    setNotes(notesForPatient(nextPatientId))
  }

  async function handleReview(input: {
    ruleId: string
    action: ReviewActionType
    modifiedText?: string
    clinicianNote?: string
  }) {
    if (!result) return
    setBusyRuleId(input.ruleId)
    setError(null)
    try {
      await recordReview({
        consultationId: result.consultation_id,
        promptRuleId: input.ruleId,
        action: input.action,
        modifiedText: input.modifiedText,
        clinicianNote: input.clinicianNote,
      })
      setAudit(await listReviews(result.consultation_id))
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Review action failed')
    } finally {
      setBusyRuleId(null)
    }
  }

  function handleStartOver() {
    setStep(1)
    setPatientId('syn-001')
    setActiveVignette(defaultVignetteKeyForPatient('syn-001'))
    setNotes(notesForPatient('syn-001'))
    setResult(null)
    setAudit([])
    setError(null)
    setBusyRuleId(null)
  }

  return (
    <main className="page page-stepped">
      {step === 1 ? (
        <PatientStep
          patientId={patientId}
          error={error}
          onPatientIdChange={handlePatientChange}
          onContinue={continueToNotes}
        />
      ) : null}

      {step === 2 ? (
        <NotesStep
          patientId={patientId}
          notes={notes}
          activeVignette={activeVignette}
          submitting={submitting}
          error={error}
          onNotesChange={(value) => {
            setNotes(value)
            setActiveVignette('')
          }}
          onLoadVignette={handleLoadVignette}
          onClearNotes={() => {
            setNotes('')
            setActiveVignette('')
            setError(null)
          }}
          onBack={() => goTo(1)}
          onContinue={() => void runDecisionSupport()}
        />
      ) : null}

      {step === 3 && result ? (
        <SuggestionsStep
          result={result}
          audit={audit}
          busyRuleId={busyRuleId}
          error={error}
          onBack={() => goTo(2)}
          onContinue={() => goTo(4)}
          onReview={handleReview}
        />
      ) : null}

      {step === 4 && result ? (
        <AuditStep
          result={result}
          audit={audit}
          onBack={() => goTo(3)}
          onStartOver={handleStartOver}
        />
      ) : null}
    </main>
  )
}
