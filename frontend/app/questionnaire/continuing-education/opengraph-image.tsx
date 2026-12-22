import { OG_SIZE, renderOgImage } from "@/lib/og-image"

export const alt = "Continuing education questionnaire for New Jersey real estate agents"
export const size = OG_SIZE
export const contentType = "image/png"

export default function Image() {
  return renderOgImage({
    eyebrow: "For Licensed Agents",
    title: "Don't Just Earn CE Credits. Build a Better Business!",
    cta: "Get My Course Recommendations →",
    note: "Continuing education and career development",
  })
}
