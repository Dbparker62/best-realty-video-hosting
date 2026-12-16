import type { Metadata } from "next"
import { Assessment } from "@/components/assessment"

export const metadata: Metadata = { alternates: { canonical: "/" } }

export default function Page() {
  return <Assessment />
}
