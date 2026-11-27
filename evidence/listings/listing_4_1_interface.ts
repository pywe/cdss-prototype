// Listing 4.1 — Clinician interface: collect patient id and notes, submit to FastAPI,
// and handle success or error. Source: frontend/src/api.ts and ConsultationPage.tsx

async function readError(response: Response): Promise<string> {
  try {
    const data = await response.json()
    if (typeof data.detail === 'string') return data.detail
    return JSON.stringify(data.detail ?? data)
  } catch {
    return response.statusText || 'Request failed'
  }
}

export async function createConsultation(
  patientId: string,
  consultationNotes: string,
): Promise<ConsultationResponse> {
  const response = await fetch('/consultations', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      patient_id: patientId,
      consultation_notes: consultationNotes,
    }),
  })
  if (!response.ok) throw new Error(await readError(response))
  return response.json()
}

async function runDecisionSupport() {
  setSubmitting(true)
  setError(null)
  try {
    const data = await createConsultation(patientId.trim(), notes.trim())
    setResult(data)
    setAudit(await listReviews(data.consultation_id))
    goTo(3) // Suggestions step
  } catch (err) {
    setError(err instanceof Error ? err.message : 'Submission failed')
  } finally {
    setSubmitting(false)
  }
}
