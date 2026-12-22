import { attributionPayload } from "./attribution"
import { API_BASE_URL, parseApiError } from "./api"

export interface CeOption {
  id: string
  label: string
  description: string
  /** Picking this clears the other answers (e.g. "Continuing education only"). */
  exclusive: boolean
}

export interface CeQuestion {
  id: string
  prompt: string
  kind: "single" | "multi" | "text"
  options: CeOption[]
}

export interface CeAnswer {
  optionIds: string[]
  /** The open question's answer, or what was typed for "Other". */
  text: string
}

export interface CeCourse {
  id: string
  title: string
  description: string
  reason: string
}

export interface CeResult {
  firstName: string
  summary: string
  courses: CeCourse[]
  emailSent: boolean
}

export async function getContinuingEducationQuestions(): Promise<CeQuestion[]> {
  const response = await fetch(`${API_BASE_URL}/continuing-education-questionnaire/questions`)
  if (!response.ok) throw new Error(await parseApiError(response))
  return (await response.json()) as CeQuestion[]
}

export async function submitContinuingEducation(payload: {
  firstName: string
  lastName: string
  email: string
  phone: string
  brokerage: string
  emailConsent: boolean
  emailConsentText: string
  smsConsent: boolean
  smsConsentText: string
  answers: Record<string, CeAnswer>
}): Promise<CeResult> {
  const response = await fetch(`${API_BASE_URL}/continuing-education-questionnaire/submit`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      first_name: payload.firstName,
      last_name: payload.lastName,
      email: payload.email,
      phone: payload.phone || null,
      brokerage: payload.brokerage || null,
      email_consent: payload.emailConsent,
      email_consent_text: payload.emailConsent ? payload.emailConsentText : null,
      sms_consent: payload.smsConsent,
      sms_consent_text: payload.smsConsent ? payload.smsConsentText : null,
      attribution: attributionPayload(),
      answers: Object.entries(payload.answers).map(([questionId, a]) => ({
        question_id: questionId,
        option_ids: a.optionIds,
        text: a.text.trim() || null,
      })),
    }),
  })
  if (!response.ok) throw new Error(await parseApiError(response))
  const data = (await response.json()) as {
    first_name: string
    summary: string
    courses: CeCourse[]
    email_sent: boolean
  }
  return {
    firstName: data.first_name,
    summary: data.summary,
    courses: data.courses,
    emailSent: data.email_sent,
  }
}
