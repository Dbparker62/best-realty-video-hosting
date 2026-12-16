"use client"

import Link from "next/link"
import { useCallback, useEffect, useMemo, useRef, useState, type FormEvent } from "react"
import { trackQuizSubmit, trackQuizSubmitError, useQuizFunnelTracking, type QuizStepInfo } from "@/lib/analytics"
import {
  getQuestions,
  submitAssessment,
  type Answers,
  type AssessmentResult,
  type Question,
} from "@/lib/assessment-api"
import { suggestEmail } from "@/lib/email-suggest"
import { BRUCE_PHONE, BRUCE_PHONE_HREF, CONTACT_CONSENT_TEXT } from "@/lib/site"

const QUIZ = "agent_career"

export function Assessment() {
  const [questions, setQuestions] = useState<Question[] | null>(null)
  const [loadFailed, setLoadFailed] = useState(false)
  /** -1 = intro; questions.length = contact details. */
  const [step, setStep] = useState(-1)
  const [answers, setAnswers] = useState<Answers>({})
  const [result, setResult] = useState<AssessmentResult | null>(null)

  const [name, setName] = useState("")
  const [email, setEmail] = useState("")
  const [phone, setPhone] = useState("")
  const [consent, setConsent] = useState(false)
  const [emailBlurred, setEmailBlurred] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [submitFailed, setSubmitFailed] = useState(false)
  const [copyStatus, setCopyStatus] = useState("")

  const heading = useRef<HTMLHeadingElement>(null)

  const load = useCallback(() => {
    setLoadFailed(false)
    getQuestions()
      .then(setQuestions)
      .catch(() => setLoadFailed(true))
  }, [])
  useEffect(load, [load])

  const count = questions?.length ?? 0
  const question = questions?.[step]
  const onContact = step >= 0 && step === count

  // Move to the top and announce the new screen on every step.
  useEffect(() => {
    if (step < 0 && !result) return
    window.scrollTo(0, 0)
    heading.current?.focus()
  }, [step, result])

  const trackedStep = useMemo<QuizStepInfo | undefined>(() => {
    if (onContact) return { type: "contact" }
    return question ? { type: "question", questionId: question.id, questionNumber: step + 1 } : undefined
  }, [onContact, question, step])
  useQuizFunnelTracking(QUIZ, trackedStep, step, count + 1)

  const emailSuggestion = emailBlurred ? suggestEmail(email) : null

  function saveAnswer(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!question) return
    const values = new FormData(event.currentTarget).getAll("answer").map(String).filter(Boolean)
    if (!values.length) return
    setAnswers((prev) => ({ ...prev, [question.id]: question.kind === "number" ? Number(values[0]) : values }))
    setStep(step + 1)
  }

  function skip() {
    if (!question) return
    setAnswers(({ [question.id]: _skipped, ...rest }) => rest)
    setStep(step + 1)
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (submitting) return
    setSubmitting(true)
    setSubmitFailed(false)
    try {
      const review = await submitAssessment(
        {
          name: name.trim(),
          email: email.trim(),
          phone: phone.trim(),
          contactConsent: consent,
          consentText: CONTACT_CONSENT_TEXT,
        },
        answers
      )
      setResult(review)
      trackQuizSubmit(QUIZ, "completed")
    } catch {
      trackQuizSubmitError(QUIZ)
      setSubmitFailed(true)
    } finally {
      setSubmitting(false)
    }
  }

  async function copySummary() {
    if (!result) return
    const text =
      "2027 Career Assessment\n" +
      result.answers.map((a) => `${a.question} ${a.answer}`).join("\n") +
      "\n\n" +
      result.insights.join("\n")
    try {
      await navigator.clipboard.writeText(text)
      setCopyStatus("Summary copied.")
    } catch {
      setCopyStatus("Clipboard unavailable. You can select and copy the results on this page.")
    }
  }

  function restart() {
    setResult(null)
    setAnswers({})
    setCopyStatus("")
    setStep(-1)
  }

  if (result) {
    return (
      <section>
        <div className="eyebrow">Your personal career review</div>
        <h1 ref={heading} tabIndex={-1}>{result.headline}</h1>
        <p className="muted" role="status">
          {result.emailSent
            ? `We emailed a copy to ${email.trim()} and shared your results with the Bruce Parker Team.`
            : "Your results were shared with the Bruce Parker Team."}
        </p>
        <div className="metrics">
          {result.metrics.map((m) => (
            <div className="metric" key={m.label}>
              <strong>{m.value ?? "—"}</strong>
              {m.label}
            </div>
          ))}
        </div>
        <h2>Areas to explore</h2>
        {result.insights.map((insight) => (
          <p key={insight}>{insight}</p>
        ))}
        <p className="muted">
          This is a self-reflection tool, not a validated prediction of sales or income. No brokerage can guarantee
          production.
        </p>
        <h2>Could a different approach help?</h2>
        <p>
          Explore lead generation, listing development, coaching and compensation options in a private conversation
          with Bruce Parker, Broker-Owner of Best Realty LLC, Highland Park, NJ. There is no obligation to change
          offices.
        </p>
        <a className="cta" href={BRUCE_PHONE_HREF}>Call Bruce: {BRUCE_PHONE}</a>
        <p>
          <button type="button" className="secondary" onClick={copySummary}>Copy my assessment summary</button>
        </p>
        <p role="status" className="muted">{copyStatus}</p>
        <button type="button" className="secondary" onClick={restart}>Start again</button>
      </section>
    )
  }

  if (step < 0) {
    return (
      <section>
        <div className="eyebrow">Free career assessment · 2027</div>
        <h1>Is your real estate career where you want it to be?</h1>
        <p>
          Find out where you stand today, what may be holding you back, and what it would take to reach your goals in
          2027.
        </p>
        <p>
          Evaluate your production, lead sources, brokerage support and growth opportunities. Receive an immediate
          personal summary.
        </p>
        <button type="button" disabled={!questions} onClick={() => setStep(0)}>
          Start my career assessment →
        </button>
        {loadFailed && (
          <p className="error" role="alert">
            We couldn&apos;t load the assessment.{" "}
            <button type="button" className="link" onClick={load}>Try again</button>
          </p>
        )}
        <p className="muted">
          Allow approximately 5 minutes. At the end, we ask for your name and email to show your results. Your answers
          and contact details go to Bruce Parker&apos;s team at Best Realty LLC, as described in our{" "}
          <Link href="/privacy">Privacy Policy</Link>.
        </p>
      </section>
    )
  }

  const percent = Math.round(((step + 1) / (count + 1)) * 100)
  const progress = (
    <div
      className="track"
      role="progressbar"
      aria-label="Assessment progress"
      aria-valuemin={0}
      aria-valuemax={100}
      aria-valuenow={percent}
    >
      <div className="bar" style={{ width: `${percent}%` }} />
    </div>
  )

  if (onContact) {
    return (
      <section>
        <div className="eyebrow">Last step</div>
        <p className="muted">Your results are ready</p>
        {progress}
        <h2 ref={heading} tabIndex={-1}>Where should we send your results?</h2>
        <p>
          You&apos;ll see them on the next screen. We also send them to you and to Bruce Parker&apos;s team at Best
          Realty LLC.
        </p>
        <form onSubmit={handleSubmit}>
          <label className="field">
            Name
            <input
              type="text"
              autoComplete="name"
              required
              maxLength={100}
              value={name}
              onChange={(e) => setName(e.target.value)}
            />
          </label>
          <label className="field">
            Email
            <input
              type="email"
              autoComplete="email"
              required
              maxLength={254}
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              onBlur={() => setEmailBlurred(true)}
            />
          </label>
          {emailSuggestion && (
            <p className="muted" role="status">
              Did you mean{" "}
              <button type="button" className="link" onClick={() => setEmail(emailSuggestion)}>{emailSuggestion}</button>?
            </p>
          )}
          <label className="field">
            Phone (optional)
            <input
              type="tel"
              autoComplete="tel"
              maxLength={30}
              value={phone}
              onChange={(e) => setPhone(e.target.value)}
            />
          </label>
          <label className="consent">
            <input type="checkbox" required checked={consent} onChange={(e) => setConsent(e.target.checked)} />
            <span>{CONTACT_CONSENT_TEXT}</span>
          </label>
          <p className="muted">
            See our <a href="/privacy" target="_blank" rel="noopener">Privacy Policy</a>.
          </p>
          {submitFailed && (
            <p className="error" role="alert">
              We couldn&apos;t send your assessment. Your answers are still here. Check your email address and try again,
              or call <a href={BRUCE_PHONE_HREF}>{BRUCE_PHONE}</a>.
            </p>
          )}
          <nav>
            <button type="button" className="secondary" disabled={submitting} onClick={() => setStep(step - 1)}>
              Back
            </button>
            <button type="submit" disabled={submitting}>{submitting ? "Sending…" : "See my results →"}</button>
          </nav>
        </form>
      </section>
    )
  }

  if (!question) return null
  const saved = answers[question.id]
  return (
    <section>
      <div className="eyebrow">{question.category}</div>
      <p className="muted">Question {step + 1} of {count}</p>
      {progress}
      <form key={question.id} onSubmit={saveAnswer}>
        <h2 id="question" ref={heading} tabIndex={-1}>{question.prompt}</h2>
        {question.kind === "number" ? (
          <input
            type="number"
            name="answer"
            required
            step={1}
            min={question.min ?? undefined}
            max={question.max ?? undefined}
            placeholder={question.placeholder ?? undefined}
            defaultValue={typeof saved === "number" ? saved : ""}
            aria-labelledby="question"
          />
        ) : (
          <div role={question.kind === "multi" ? "group" : "radiogroup"} aria-labelledby="question">
            {question.kind === "multi" && <p className="muted">Choose all that apply.</p>}
            {question.options.map((option) => (
              <label className="choice" key={option}>
                <input
                  type={question.kind === "multi" ? "checkbox" : "radio"}
                  name="answer"
                  value={option}
                  required={question.kind === "single"}
                  defaultChecked={Array.isArray(saved) && saved.includes(option)}
                />
                {option}
              </label>
            ))}
          </div>
        )}
        <nav>
          <button type="button" className="secondary" disabled={step === 0} onClick={() => setStep(step - 1)}>
            Back
          </button>
          <button type="submit">Continue →</button>
        </nav>
        <button type="button" className="skip" onClick={skip}>Skip this question</button>
      </form>
    </section>
  )
}
