export type ReviewActionType = 'accept' | 'modify' | 'reject'

export type FhirFetchStatus = 'ok' | 'missing' | 'empty' | 'failed'

export interface ExtractedEntity {
  text: string
  label: string
  negated: boolean
  start: number
  end: number
}

export interface ClinicalExtraction {
  entities: ExtractedEntity[]
  symptoms: string[]
  medications: string[]
  allergies: string[]
  negated_findings: string[]
  durations: string[]
  vitals_mentioned: string[]
}

export interface ClinicalPrompt {
  rule_id: string
  title: string
  rationale: string
  severity: 'info' | 'warning' | 'alert' | 'critical' | string
  source: string
}

export interface FhirPatientSummary {
  status: FhirFetchStatus
  patient_id: string
  display_name?: string | null
  gender?: string | null
  birth_date?: string | null
  conditions: string[]
  allergies: string[]
  medications: string[]
  detail?: string | null
}

export interface ConsultationResponse {
  consultation_id: string
  patient: FhirPatientSummary
  extraction: ClinicalExtraction
  prompts: ClinicalPrompt[]
  disclaimer: string
}

export interface AuditRecord {
  id: number
  consultation_id: string
  prompt_rule_id: string
  action: ReviewActionType
  modified_text?: string | null
  clinician_note?: string | null
  timestamp: string
}

export interface SyntheticPatientOption {
  id: string
  name: string
  givenName: string
  familyName: string
  gender: 'female' | 'male' | 'other' | 'unknown'
  birthDate: string
  summary: string
  conditions: string[]
  allergies: string[]
  medications: string[]
  encounterType: string
}
