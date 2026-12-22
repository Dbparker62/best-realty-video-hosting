"use client"

import type { FormEvent } from "react"
import { useEffect, useMemo, useRef, useState } from "react"
import useSWR from "swr"
import Link from "next/link"
import { ArrowRight, CheckCircle2, GraduationCap, Mail } from "lucide-react"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Checkbox } from "@/components/ui/checkbox"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Progress } from "@/components/ui/progress"
import { RadioGroup, RadioGroupItem } from "@/components/ui/radio-group"
import { Skeleton } from "@/components/ui/skeleton"
import { Textarea } from "@/components/ui/textarea"
import {
  getContinuingEducationQuestions,
  submitContinuingEducation,
  type CeAnswer,
  type CeOption,
  type CeQuestion,
  type CeResult,
} from "@/lib/continuing-education-api"
import {
  trackQuizSubmit,
  trackQuizSubmitError,
  useQuizFunnelTracking,
  type QuizStepInfo,
} from "@/lib/analytics"
import { suggestEmail } from "@/lib/email-suggest"
import { CE_COURSES_URL, SITE_NAME } from "@/lib/site"

const QUIZ = "continuing_education"

/** Short pause after picking an answer so the selection is visible before advancing. */
const AUTO_ADVANCE_MS = 350
const OTHER = "other"
const TEXT_MAX = 500
const NO_ANSWER: CeAnswer = { optionIds: [], text: "" }

/** Sent with the submission and saved with the lead as the record of what was agreed to. */
const EMAIL_CONSENT_TEXT =
  "I would like to receive email announcements about upcoming classes and career development opportunities."
const SMS_CONSENT_TEXT =
  `I agree to receive automated marketing text messages from ${SITE_NAME}. Consent is optional. ` +
  "Message and data rates may apply. Reply STOP to unsubscribe."

const cardClass = "rounded-2xl border-primary/10 shadow-lg shadow-primary/5"
const optionClass =
  "group flex cursor-pointer items-center gap-4 rounded-xl border bg-card p-4 transition-all hover:border-primary/40 hover:bg-primary/[0.03] has-[:focus-visible]:ring-2 has-[:focus-visible]:ring-ring"
const letterClass =
  "flex h-8 w-8 shrink-0 items-center justify-center rounded-lg border bg-muted text-xs font-semibold text-muted-foreground transition-colors"

export function ContinuingEducationQuiz() {
  const { data: questions, isLoading, error } = useSWR(
    `quiz-questions-${QUIZ}`,
    getContinuingEducationQuestions
  )
  const total = questions?.length ?? 0

  const [stepIndex, setStepIndex] = useState(0)
  const [answers, setAnswers] = useState<Record<string, CeAnswer>>({})
  const [result, setResult] = useState<CeResult | null>(null)
  const [sentTo, setSentTo] = useState("")
  const advanceTimer = useRef<ReturnType<typeof setTimeout> | null>(null)

  const question = questions?.[stepIndex]
  const answer = (question && answers[question.id]) ?? NO_ANSWER
  const onContactStep = total > 0 && stepIndex === total

  const trackedStep = useMemo<QuizStepInfo | undefined>(() => {
    if (onContactStep) return { type: "contact" }
    return question
      ? { type: "question", questionId: question.id, questionNumber: stepIndex + 1 }
      : undefined
  }, [onContactStep, question, stepIndex])
  useQuizFunnelTracking(QUIZ, trackedStep, stepIndex, total ? total + 1 : 0)

  function cancelAdvance() {
    if (advanceTimer.current) clearTimeout(advanceTimer.current)
  }
  useEffect(() => cancelAdvance, [])

  function goTo(index: number) {
    cancelAdvance()
    setStepIndex(Math.max(0, Math.min(index, total)))
  }

  function setAnswer(questionId: string, patch: Partial<CeAnswer>) {
    setAnswers((prev) => ({
      ...prev,
      [questionId]: { ...(prev[questionId] ?? NO_ANSWER), ...patch },
    }))
  }

  function selectSingle(questionId: string, optionId: string) {
    setAnswer(questionId, { optionIds: [optionId] })
    cancelAdvance()
    const next = stepIndex + 1
    advanceTimer.current = setTimeout(() => setStepIndex(next), AUTO_ADVANCE_MS)
  }

  function toggleMultiple(q: CeQuestion, option: CeOption) {
    const current = answers[q.id]?.optionIds ?? []
    let next: string[]
    if (current.includes(option.id)) {
      next = current.filter((id) => id !== option.id)
    } else if (option.exclusive) {
      next = [option.id]
    } else {
      const exclusiveIds = q.options.filter((o) => o.exclusive).map((o) => o.id)
      next = [...current.filter((id) => !exclusiveIds.includes(id)), option.id]
    }
    setAnswer(q.id, { optionIds: next })
  }

  if (result) return <Results result={result} email={sentTo} />

  const progressPercent = total ? Math.round(((stepIndex + 1) / (total + 1)) * 100) : 0

  return (
    <div className="bg-gradient-to-b from-primary/[0.06] via-background to-background">
      <div className="mx-auto max-w-2xl px-4 py-8 sm:px-6 sm:py-12 lg:px-8">
        <div className="mb-8">
          <span className="mb-4 inline-flex items-center gap-2 rounded-full border border-brand/15 bg-white px-3 py-1 text-xs font-semibold uppercase tracking-wider text-brand shadow-sm">
            <span className="h-1.5 w-1.5 rounded-full bg-brand" />
            Continuing Education and Career Development
          </span>
          <div className="mb-5 flex items-center gap-4">
            <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-gradient-to-br from-brand to-brand/80 text-brand-foreground shadow-md shadow-brand/20">
              <GraduationCap className="h-5 w-5" />
            </div>
            <h1 className="text-balance text-2xl font-bold tracking-tight text-foreground sm:text-3xl">
              Don&apos;t Just Earn CE Credits. Build a Better Real Estate Business!
            </h1>
          </div>
          {stepIndex === 0 && (
            <div className="mb-5 space-y-2 text-sm leading-relaxed text-muted-foreground">
              <p>
                Continuing education should be more than a licensing requirement. It should help you
                develop new skills, increase your production and become a more knowledgeable real
                estate professional.
              </p>
              <p>
                Complete this brief questionnaire to help us recommend classes that match your
                professional goals.
              </p>
            </div>
          )}
          {total > 0 && (
            <div className="space-y-2">
              <div className="flex items-center justify-between text-xs font-medium text-muted-foreground">
                <span>
                  {onContactStep
                    ? "Last step — your recommendations"
                    : `Question ${stepIndex + 1} of ${total}`}
                </span>
                <span className="text-primary">{progressPercent}%</span>
              </div>
              <Progress value={progressPercent} className="h-2.5" aria-label="Questionnaire progress" />
            </div>
          )}
        </div>

        {isLoading ? (
          <Card className={cardClass}>
            <CardContent className="space-y-4 pt-6">
              <Skeleton className="h-6 w-3/4" />
              <Skeleton className="h-14 w-full" />
              <Skeleton className="h-14 w-full" />
              <Skeleton className="h-14 w-full" />
            </CardContent>
          </Card>
        ) : error || !total ? (
          <Card className={cardClass}>
            <CardContent className="py-8 text-center text-destructive">
              Could not load questions. Please try again later.
            </CardContent>
          </Card>
        ) : question ? (
          <Card
            key={question.id}
            className={`${cardClass} animate-in fade-in slide-in-from-right-4 duration-300`}
          >
            <CardHeader>
              <CardTitle id="ce-prompt" className="text-xl leading-snug">
                {question.prompt}
              </CardTitle>
              {question.kind !== "single" && (
                <CardDescription>
                  {question.kind === "multi" ? "Select all that apply." : "Optional."}
                </CardDescription>
              )}
            </CardHeader>
            <CardContent className="space-y-6">
              {question.kind === "single" && (
                <RadioGroup
                  aria-labelledby="ce-prompt"
                  value={answer.optionIds[0] ?? ""}
                  onValueChange={(value) => selectSingle(question.id, value)}
                  className="space-y-3"
                >
                  {question.options.map((option, i) => (
                    <label
                      key={option.id}
                      htmlFor={`${question.id}-${option.id}`}
                      className={`${optionClass} has-[[data-state=checked]]:border-primary has-[[data-state=checked]]:bg-primary/5 has-[[data-state=checked]]:ring-1 has-[[data-state=checked]]:ring-primary`}
                    >
                      {/* The radio stays for keyboard and screen readers; the letter badge is the visual. */}
                      <RadioGroupItem
                        value={option.id}
                        id={`${question.id}-${option.id}`}
                        className="sr-only"
                      />
                      <span
                        aria-hidden
                        className={`${letterClass} group-has-[[data-state=checked]]:border-primary group-has-[[data-state=checked]]:bg-primary group-has-[[data-state=checked]]:text-primary-foreground`}
                      >
                        {String.fromCharCode(65 + i)}
                      </span>
                      <span className="text-sm font-medium leading-relaxed">{option.label}</span>
                    </label>
                  ))}
                </RadioGroup>
              )}

              {question.kind === "multi" && (
                <div role="group" aria-labelledby="ce-prompt" className="space-y-3">
                  {question.options.map((option) => {
                    const selected = answer.optionIds.includes(option.id)
                    return (
                      <label
                        key={option.id}
                        className={`${optionClass} ${
                          selected ? "border-primary bg-primary/5 ring-1 ring-primary" : ""
                        }`}
                      >
                        <Checkbox
                          checked={selected}
                          onCheckedChange={() => toggleMultiple(question, option)}
                          className="h-5 w-5"
                        />
                        <span className="text-sm leading-relaxed">
                          <span className="font-medium">{option.label}</span>
                          {option.description && (
                            <span className="mt-1 block text-muted-foreground">
                              {option.description}
                            </span>
                          )}
                        </span>
                      </label>
                    )
                  })}
                  {answer.optionIds.includes(OTHER) && (
                    <Input
                      aria-label="Other: please specify"
                      placeholder="Please specify"
                      className="h-11"
                      maxLength={TEXT_MAX}
                      value={answer.text}
                      onChange={(e) => setAnswer(question.id, { text: e.target.value })}
                      autoFocus
                    />
                  )}
                  {question.id === "classes" && (
                    <p aria-live="polite" className="text-sm font-medium text-muted-foreground">
                      {answer.optionIds.length}{" "}
                      {answer.optionIds.length === 1 ? "course" : "courses"} selected
                    </p>
                  )}
                </div>
              )}

              {question.kind === "text" && (
                <Textarea
                  aria-labelledby="ce-prompt"
                  className="min-h-28"
                  maxLength={TEXT_MAX}
                  value={answer.text}
                  onChange={(e) => setAnswer(question.id, { text: e.target.value })}
                />
              )}

              <div className="flex justify-between gap-3 pt-2">
                <Button
                  type="button"
                  variant="ghost"
                  disabled={stepIndex === 0}
                  onClick={() => goTo(stepIndex - 1)}
                >
                  ← Back
                </Button>
                <Button
                  type="button"
                  disabled={question.kind === "single" && answer.optionIds.length === 0}
                  onClick={() => goTo(stepIndex + 1)}
                >
                  {question.kind !== "single" && !answer.optionIds.length && !answer.text.trim()
                    ? "Skip →"
                    : "Next →"}
                </Button>
              </div>
            </CardContent>
          </Card>
        ) : (
          <ContactStep
            answers={answers}
            onBack={() => goTo(total - 1)}
            onDone={(r, email) => {
              setSentTo(email)
              setResult(r)
              window.scrollTo({ top: 0, behavior: "smooth" })
            }}
          />
        )}

        <div className="mt-8 text-center text-xs text-muted-foreground">
          <Link href="/questionnaire/leadership" className="underline hover:text-foreground">
            Thinking about building a team or becoming a broker? Take that quiz instead
          </Link>
        </div>
      </div>
    </div>
  )
}

function ContactStep({
  answers,
  onBack,
  onDone,
}: {
  answers: Record<string, CeAnswer>
  onBack: () => void
  onDone: (result: CeResult, email: string) => void
}) {
  const [firstName, setFirstName] = useState("")
  const [lastName, setLastName] = useState("")
  const [email, setEmail] = useState("")
  const [emailBlurred, setEmailBlurred] = useState(false)
  const [phone, setPhone] = useState("")
  const [brokerage, setBrokerage] = useState("")
  const [emailConsent, setEmailConsent] = useState(false)
  const [smsConsent, setSmsConsent] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [submitError, setSubmitError] = useState<string | null>(null)

  const emailSuggestion = emailBlurred ? suggestEmail(email) : null
  const phoneMissing = smsConsent && !phone.trim()
  const canSubmit =
    Boolean(firstName.trim() && lastName.trim() && email.trim()) && !phoneMissing && !submitting

  async function handleSubmit(e: FormEvent) {
    e.preventDefault()
    if (!canSubmit) return
    setSubmitting(true)
    setSubmitError(null)
    try {
      const result = await submitContinuingEducation({
        firstName: firstName.trim(),
        lastName: lastName.trim(),
        email: email.trim(),
        phone: phone.trim(),
        brokerage: brokerage.trim(),
        emailConsent,
        emailConsentText: EMAIL_CONSENT_TEXT,
        smsConsent,
        smsConsentText: SMS_CONSENT_TEXT,
        answers,
      })
      // Answers stay out of analytics, as the privacy policy says.
      trackQuizSubmit(QUIZ, "submitted")
      onDone(result, email.trim())
    } catch (err) {
      trackQuizSubmitError(QUIZ)
      setSubmitError(err instanceof Error ? err.message : "Could not submit")
      setSubmitting(false)
    }
  }

  return (
    <Card className={`${cardClass} animate-in fade-in slide-in-from-right-4 duration-300`}>
      <CardHeader>
        <CardTitle className="text-xl">Receive Your Personalized Course Recommendations</CardTitle>
        <CardDescription>We&apos;ll show them on the next screen and email you a copy.</CardDescription>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="grid gap-4 sm:grid-cols-2">
            <div className="space-y-2">
              <Label htmlFor="ce-first">First name</Label>
              <Input
                id="ce-first"
                className="h-11"
                autoComplete="given-name"
                maxLength={60}
                value={firstName}
                onChange={(e) => setFirstName(e.target.value)}
                required
                autoFocus
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="ce-last">Last name</Label>
              <Input
                id="ce-last"
                className="h-11"
                autoComplete="family-name"
                maxLength={60}
                value={lastName}
                onChange={(e) => setLastName(e.target.value)}
                required
              />
            </div>
          </div>
          <div className="space-y-2">
            <Label htmlFor="ce-email">Email address</Label>
            <Input
              id="ce-email"
              className="h-11"
              type="email"
              autoComplete="email"
              placeholder="you@example.com"
              value={email}
              onChange={(e) => {
                setEmail(e.target.value)
                setEmailBlurred(false)
              }}
              onBlur={() => setEmailBlurred(true)}
              required
            />
            {emailSuggestion && (
              <p className="text-sm text-muted-foreground">
                Did you mean{" "}
                <button
                  type="button"
                  className="font-medium text-primary underline underline-offset-2"
                  onClick={() => setEmail(emailSuggestion)}
                >
                  {emailSuggestion}
                </button>
                ?
              </p>
            )}
          </div>
          <div className="space-y-2">
            <Label htmlFor="ce-phone">
              Cell phone number{" "}
              {!smsConsent && <span className="text-muted-foreground">(optional)</span>}
            </Label>
            <Input
              id="ce-phone"
              className="h-11"
              type="tel"
              autoComplete="tel"
              maxLength={30}
              placeholder="(555) 555-5555"
              value={phone}
              onChange={(e) => setPhone(e.target.value)}
              required={smsConsent}
            />
            {phoneMissing && (
              <p className="text-sm text-muted-foreground">
                Enter your cell phone number to get text messages, or uncheck that box below.
              </p>
            )}
          </div>
          <div className="space-y-2">
            <Label htmlFor="ce-brokerage">
              Current brokerage <span className="text-muted-foreground">(optional)</span>
            </Label>
            <Input
              id="ce-brokerage"
              className="h-11"
              autoComplete="organization"
              maxLength={120}
              value={brokerage}
              onChange={(e) => setBrokerage(e.target.value)}
            />
          </div>

          <div className="space-y-4 rounded-xl border bg-muted/40 p-4">
            <div className="flex items-start gap-3">
              <Checkbox
                id="ce-email-consent"
                checked={emailConsent}
                onCheckedChange={(c) => setEmailConsent(c === true)}
                className="mt-0.5 h-5 w-5"
              />
              <Label htmlFor="ce-email-consent" className="block text-xs font-normal leading-relaxed">
                {EMAIL_CONSENT_TEXT}
              </Label>
            </div>
            <div className="flex items-start gap-3">
              <Checkbox
                id="ce-sms-consent"
                checked={smsConsent}
                onCheckedChange={(c) => setSmsConsent(c === true)}
                className="mt-0.5 h-5 w-5"
              />
              <Label htmlFor="ce-sms-consent" className="block text-xs font-normal leading-relaxed">
                {SMS_CONSENT_TEXT}
              </Label>
            </div>
            <p className="text-xs text-muted-foreground">
              See our{" "}
              <Link href="/privacy" target="_blank" className="underline hover:text-foreground">
                Privacy Policy
              </Link>
              .
            </p>
          </div>

          {submitError && (
            <p role="alert" className="text-sm text-destructive">
              {submitError}
            </p>
          )}
          <div className="flex flex-wrap justify-between gap-3 pt-2">
            <Button type="button" variant="ghost" onClick={onBack}>
              ← Back
            </Button>
            <Button type="submit" size="lg" disabled={!canSubmit} className="shadow-lg shadow-primary/20">
              {submitting ? "Sending…" : "Get My Course Recommendations"}
            </Button>
          </div>
        </form>
      </CardContent>
    </Card>
  )
}

function Results({ result, email }: { result: CeResult; email: string }) {
  return (
    <div className="bg-gradient-to-b from-primary/[0.06] via-background to-background">
      <div className="mx-auto max-w-2xl px-4 py-12 sm:px-6 sm:py-16 lg:px-8">
        <Card className="overflow-hidden rounded-2xl border-primary/15 py-0 shadow-xl shadow-primary/10">
          <div className="bg-gradient-to-br from-brand via-brand to-brand/85 px-6 py-10 text-center text-brand-foreground">
            <div className="mx-auto mb-4 flex h-14 w-14 items-center justify-center rounded-full bg-white/15 ring-4 ring-white/10">
              <CheckCircle2 className="h-8 w-8" />
            </div>
            <h1 className="text-2xl font-bold">
              Here are your course recommendations, {result.firstName}.
            </h1>
          </div>
          <CardContent className="space-y-6 px-6 py-8 sm:px-8">
            <p className="text-center text-lg font-medium text-foreground">{result.summary}</p>
            <ul className="space-y-3">
              {result.courses.map((course) => (
                <li key={course.id} className="rounded-xl border-l-4 border-primary bg-muted/60 p-5">
                  {course.reason && (
                    <p className="text-xs font-semibold uppercase tracking-wider text-primary">
                      {course.reason}
                    </p>
                  )}
                  <p className="mt-1 font-semibold text-foreground">{course.title}</p>
                  <p className="mt-1 text-sm leading-relaxed text-muted-foreground">
                    {course.description}
                  </p>
                </li>
              ))}
            </ul>
            <p className="flex items-center justify-center gap-2 rounded-xl border border-success/20 bg-success/10 px-4 py-3 text-center text-sm text-foreground">
              <Mail className="h-4 w-4 shrink-0 text-success" />
              {result.emailSent
                ? `We emailed a copy to ${email}. Reply to it to ask about class dates.`
                : "Our team received your answers. Save this page for your records."}
            </p>
            <div className="flex flex-col gap-3 sm:flex-row sm:justify-center">
              <Button asChild size="lg" className="shadow-lg shadow-primary/20">
                <a href={CE_COURSES_URL} target="_blank" rel="noopener noreferrer">
                  View Continuing Education
                  <ArrowRight className="h-4 w-4" />
                </a>
              </Button>
              <Button variant="outline" size="lg" asChild>
                <Link href="/">Back to Home</Link>
              </Button>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
