import type { AuditRecord, ConsultationResponse, ReviewActionType } from './types'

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

export async function recordReview(input: {
  consultationId: string
  promptRuleId: string
  action: ReviewActionType
  modifiedText?: string
  clinicianNote?: string
}): Promise<AuditRecord> {
  const response = await fetch('/reviews', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      consultation_id: input.consultationId,
      prompt_rule_id: input.promptRuleId,
      action: input.action,
      modified_text: input.modifiedText ?? null,
      clinician_note: input.clinicianNote ?? null,
    }),
  })
  if (!response.ok) throw new Error(await readError(response))
  return response.json()
}

export async function listReviews(consultationId: string): Promise<AuditRecord[]> {
  const response = await fetch(`/reviews/${consultationId}`)
  if (!response.ok) throw new Error(await readError(response))
  return response.json()
}
