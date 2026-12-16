import type { Metadata } from "next"
import Link from "next/link"
import { Analytics } from "@vercel/analytics/next"
import { TrackingScripts } from "@/components/tracking-scripts"
import { COMPANY, SITE_DESCRIPTION, SITE_TITLE, SITE_URL } from "@/lib/site"
import "./globals.css"

// No canonical here: it would be inherited by every page. Pages set their own.
export const metadata: Metadata = {
  metadataBase: new URL(SITE_URL),
  title: SITE_TITLE,
  description: SITE_DESCRIPTION,
  openGraph: { type: "website", siteName: COMPANY, locale: "en_US", title: SITE_TITLE, description: SITE_DESCRIPTION },
  twitter: { card: "summary" },
  icons: { icon: "/icon.svg" },
}

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>
        <header>
          <Link href="/">BEST REALTY LLC</Link> <small>Career development</small>
        </header>
        <main>{children}</main>
        <footer>
          Best Realty LLC · Highland Park, New Jersey · Career assessment · <Link href="/privacy">Privacy Policy</Link>
        </footer>
        {process.env.NODE_ENV === "production" && <Analytics />}
        <TrackingScripts />
      </body>
    </html>
  )
}
