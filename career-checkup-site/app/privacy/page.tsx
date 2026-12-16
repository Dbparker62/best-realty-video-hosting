import type { Metadata } from "next"
import { BRUCE_PHONE, BRUCE_PHONE_HREF, COMPANY, CONTACT_ADDRESS, CONTACT_EMAIL } from "@/lib/site"

// Adapted from seller-site/app/privacy/page.tsx; keep the shared sections in step.
export const metadata: Metadata = {
  title: "Privacy Policy | Best Realty Career Assessment",
  description: "How Best Realty LLC collects, uses, shares, and protects information from the career assessment.",
  alternates: { canonical: "/privacy" },
}

/** Change this whenever the policy text changes. */
const LAST_UPDATED = "December 15, 2026"

export default function PrivacyPage() {
  return (
    <article>
      <h1>Privacy Policy</h1>
      <p className="muted">Last updated: {LAST_UPDATED}</p>
      <p>
        This policy explains how {COMPANY} (&quot;we,&quot; &quot;us&quot;) collects, uses, and shares information when
        you visit this website or take our career assessment.
      </p>

      <h2>1. Information we collect</h2>
      <ul>
        <li>
          <strong>Assessment answers and contact details.</strong> When you submit the assessment, we collect your
          answers about your production, business, brokerage, and goals, your name, email address, phone number
          (optional), and a record of your agreement to be contacted, including the wording you agreed to and when. If
          you leave before submitting, your answers are not sent to us.
        </li>
        <li>
          <strong>Visit and referral information.</strong> We collect the page you landed on, the website or ad that
          referred you, and campaign tags in the link (UTM tags). We save these in your browser so we can tell which
          ads and pages bring people to the assessment.
        </li>
        <li>
          <strong>Analytics data.</strong> We use Google Analytics and Vercel Analytics to measure page visits and
          assessment steps. We may also use advertising tools such as the Meta (Facebook) Pixel to measure our ads.
          These tools may set cookies and collect device, browser, and usage information. Your answers, name, email,
          and phone number are never sent to these tools.
        </li>
      </ul>

      <h2>2. How we use your information</h2>
      <ul>
        <li>To prepare your career review and email it to you.</li>
        <li>
          To follow up about your results and career opportunities with {COMPANY} by phone, text, or email, when
          you&apos;ve agreed to be contacted.
        </li>
        <li>To understand which pages and ads work, and to improve them.</li>
        <li>To keep the site secure and comply with the law.</li>
      </ul>

      <h2>3. Phone calls and text messages</h2>
      <p>
        Before you submit the assessment, you check a box agreeing that {COMPANY} may contact you by phone, text
        message, or email, which may include automated calls or texts. We keep a record of that agreement. Message
        frequency varies, and message and data rates may apply.
      </p>
      <p>
        Reply <strong>STOP</strong> to any text to stop receiving texts, or <strong>HELP</strong> for help. You can also
        ask us to stop calling or emailing you at any time using the contact details below.
      </p>
      <p>
        We don&apos;t sell or share your mobile number or text-messaging consent with third parties or affiliates for
        their own marketing.
      </p>

      <h2>4. Who we share information with</h2>
      <p>We don&apos;t sell your personal information. We share it only as needed to run our business:</p>
      <ul>
        <li>
          <strong>Our staff,</strong> including Bruce Parker&apos;s team, so they can follow up with you.
        </li>
        <li>
          <strong>Service providers that work for us.</strong> These include website hosting (Vercel), our database and
          email delivery (Amazon Web Services), our customer relationship management system (Real Geeks), and the
          analytics tools listed above. They may use your information only to provide services to us.
        </li>
        <li>
          <strong>Legal reasons.</strong> We may share information to comply with the law, respond to legal requests, or
          protect our rights and the safety of others.
        </li>
        <li>
          <strong>Business transfers.</strong> If our business is sold or merged, information may transfer to the new
          owner under this policy.
        </li>
      </ul>

      <h2>5. Cookies and advertising choices</h2>
      <ul>
        <li>
          Google: install the{" "}
          <a href="https://tools.google.com/dlpage/gaoptout">Google Analytics opt-out browser add-on</a> or visit{" "}
          <a href="https://myadcenter.google.com/">My Ad Center</a>.
        </li>
        <li>
          Meta: adjust your <a href="https://www.facebook.com/adpreferences">Facebook ad preferences</a>.
        </li>
        <li>You can also block or delete cookies in your browser settings.</li>
      </ul>
      <p>Our site does not currently respond to &quot;Do Not Track&quot; browser signals.</p>

      <h2>6. How long we keep information</h2>
      <p>
        We keep assessment information for as long as it&apos;s useful for following up with you and running our
        business, and longer where real estate or other laws require records. When we no longer need information, we
        delete it or remove details that identify you.
      </p>

      <h2>7. Your choices and rights</h2>
      <p>
        You can ask us to show you the personal information we have about you, correct it, delete it, or give you a
        copy. You can also opt out of marketing calls, texts, and emails at any time. New Jersey residents may also have
        rights under the New Jersey Data Privacy Act, including the right to opt out of targeted advertising and the
        right to appeal our decision on a request.
      </p>
      <p>
        To make a request, contact us using the details below. We&apos;ll respond within 45 days and may need to confirm
        your identity first. If we deny your request, you can appeal by replying to our decision.
      </p>

      <h2>8. Security</h2>
      <p>
        We use reasonable safeguards, including encrypted connections and access controls, to protect your information.
        No website or online service is completely secure.
      </p>

      <h2>9. Children</h2>
      <p>This site is for adults. We don&apos;t knowingly collect personal information from children under 13.</p>

      <h2>10. Changes to this policy</h2>
      <p>
        We may update this policy. When we do, we&apos;ll change the &quot;Last updated&quot; date at the top of this
        page.
      </p>

      <h2>11. Contact us</h2>
      <p>
        {COMPANY}
        <br />
        {CONTACT_ADDRESS}
        <br />
        Email: <a href={`mailto:${CONTACT_EMAIL}`}>{CONTACT_EMAIL}</a>
        <br />
        Phone: <a href={BRUCE_PHONE_HREF}>{BRUCE_PHONE}</a>
      </p>
    </article>
  )
}
