import type { Metadata } from "next"
import { pageMetadata } from "@/lib/site"

export const metadata: Metadata = pageMetadata({
  title: "Continuing Education Questionnaire for NJ Real Estate Agents",
  description:
    "Licensed New Jersey real estate agents: answer a few quick questions and get continuing education class recommendations that match your professional goals.",
  path: "/questionnaire/continuing-education",
})

export default function Layout({ children }: { children: React.ReactNode }) {
  return children
}
