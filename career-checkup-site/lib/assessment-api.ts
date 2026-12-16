import { API_BASE_URL, parseApiError } from "./api"
import { attributionPayload } from "./attribution"

/** Questions live in the backend: app/services/agent_career_service.py */
export interface Question {
  id: string
  category: string
  prompt: string
  kind: "single" | "multi" | "number"
  options: string[]
  min: number | null
  max: number | null
  placeholder: string | null
}

/** Chosen option labels, or the typed number. Missing = skipped. */
export type Answers = Record<string, string[] | number>

export interface Contact {
  name: string
  email: string
  phone: string
  contactConsent: boolean
  consentText: string
}

export interface AssessmentResult {
  headline: string
  metrics: { label: string; value: number | null }[]
  insights: string[]
  answers: { question: string; answer: string }[]
  emailSent: boolean
}

export async function getQuestions(): Promise<Question[]> {
  const response = await fetch(`${API_BASE_URL}/agent-career-assessment/questions`)
  if (!response.ok) throw new Error(await parseApiError(response))
  return (await response.json()) as Question[]
}

export async function submitAssessment(contact: Contact, answers: Answers): Promise<AssessmentResult> {
  const response = await fetch(`${API_BASE_URL}/agent-career-assessment/submit`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      name: contact.name,
      email: contact.email,
      phone: contact.phone || null,
      contact_consent: contact.contactConsent,
      contact_consent_text: contact.consentText,
      attribution: attributionPayload(),
      answers: Object.entries(answers).map(([questionId, value]) =>
        typeof value === "number"
          ? { question_id: questionId, number: value }
          : { question_id: questionId, selected: value }
      ),
    }),
  })
  if (!response.ok) throw new Error(await parseApiError(response))
  const data = (await response.json()) as Omit<AssessmentResult, "emailSent"> & { email_sent: boolean }
  return {
    headline: data.headline,
    metrics: data.metrics,
    insights: data.insights,
    answers: data.answers,
    emailSent: data.email_sent,
  }
}
