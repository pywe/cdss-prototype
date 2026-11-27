import type { SyntheticPatientOption } from '../types'

export const PATIENTS: SyntheticPatientOption[] = [
  {
    id: 'syn-001',
    name: 'Ama Mensah',
    givenName: 'Ama',
    familyName: 'Mensah',
    gender: 'female',
    birthDate: '1988-04-12',
    summary: 'Hypertension follow-up with documented penicillin allergy',
    conditions: ['Hypertension'],
    allergies: ['Penicillin'],
    medications: ['Amlodipine'],
    encounterType: 'Telemedicine follow-up',
  },
  {
    id: 'syn-002',
    name: 'Kojo Owusu',
    givenName: 'Kojo',
    familyName: 'Owusu',
    gender: 'male',
    birthDate: '1995-11-03',
    summary: 'Demographics only. No linked conditions, allergies, or medications on FHIR',
    conditions: [],
    allergies: [],
    medications: [],
    encounterType: 'New remote consult',
  },
  {
    id: 'syn-003',
    name: 'Efua Addo',
    givenName: 'Efua',
    familyName: 'Addo',
    gender: 'female',
    birthDate: '1976-07-21',
    summary: 'Type 2 diabetes on metformin',
    conditions: ['Type 2 diabetes mellitus'],
    allergies: [],
    medications: ['Metformin'],
    encounterType: 'Chronic care review',
  },
]

export const VIGNETTES: Record<string, { label: string; notes: string; patientId: string }> = {
  complete: {
    label: 'Complete follow-up',
    patientId: 'syn-001',
    notes:
      'Patient reports headache for three days. No fever. Takes amlodipine regularly. Blood pressure today 128/78, pulse 72. No chest pain. Allergies: penicillin. Denies vomiting. Requests refill advice only.',
  },
  fever: {
    label: 'Fever, missing vitals',
    patientId: 'syn-002',
    notes:
      'Remote consult. Patient has fever and chills for two days with headache. No documented blood pressure or temperature reading during this call. No known drug allergies stated. Considering antimalarial treatment pending test.',
  },
  redFlag: {
    label: 'Red-flag chest pain',
    patientId: 'syn-001',
    notes:
      'Urgent teleconsult. Patient reports chest pain and shortness of breath since this morning. History of hypertension on amlodipine. Allergic to penicillin. No fever. BP not measured on call. Advising possible escalation.',
  },
  allergy: {
    label: 'Allergy conflict',
    patientId: 'syn-001',
    notes:
      'Patient requesting antibiotics for sore throat. Notes mention amoxicillin. FHIR record lists penicillin allergy. No fever. Duration two days. No vitals captured in this note.',
  },
  diabetes: {
    label: 'Diabetes follow-up',
    patientId: 'syn-003',
    notes:
      'Diabetes follow-up for Efua Addo. Reports good adherence to metformin. Occasional dizziness for two days. No fever. Blood pressure 124/76. Requests advice on diet and refill.',
  },
}

export function patientAgeYears(birthDate: string, onDate = new Date()): number {
  const born = new Date(birthDate)
  let age = onDate.getFullYear() - born.getFullYear()
  const monthDiff = onDate.getMonth() - born.getMonth()
  if (monthDiff < 0 || (monthDiff === 0 && onDate.getDate() < born.getDate())) {
    age -= 1
  }
  return age
}

export function formatBirthDate(birthDate: string): string {
  return new Date(birthDate).toLocaleDateString(undefined, {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  })
}

const DEFAULT_VIGNETTE_BY_PATIENT: Record<string, keyof typeof VIGNETTES> = {
  'syn-001': 'complete',
  'syn-002': 'fever',
  'syn-003': 'diabetes',
}

export function defaultVignetteKeyForPatient(patientId: string): keyof typeof VIGNETTES {
  return DEFAULT_VIGNETTE_BY_PATIENT[patientId] ?? 'complete'
}

export function notesForPatient(patientId: string): string {
  const key = defaultVignetteKeyForPatient(patientId)
  return VIGNETTES[key].notes
}
