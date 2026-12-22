import { ContinuingEducationQuiz } from "@/components/quiz/continuing-education-quiz"
import { DirectorSection } from "@/components/director-section"

/** Continuing Education and Career Development questionnaire for licensed agents. */
export default function ContinuingEducationQuestionnairePage() {
  return (
    <>
      <ContinuingEducationQuiz />
      <DirectorSection />
    </>
  )
}
