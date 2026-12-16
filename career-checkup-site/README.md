# Real Estate Career Checkup

Standalone Next.js frontend for https://realestatecareercheckup.com: a career assessment for licensed agents. It is hosted like `seller-site`, as its own Vercel project on the shared AWS backend.

## Local development

Run `npm ci`, then `npm run dev` from this directory. By default it uses the live backend, where submitting saves a real lead and sends real emails. Set `BACKEND_URL` in `.env.local` to use a local one. Run `npm run typecheck` and `npm run build` before deploying.

## Deploying

1. Deploy the backend first. The assessment can't start without its `/agent-career-assessment` routes.
2. Create a Vercel project from this repo with Root Directory `career-checkup-site`, the Next.js preset, and the variables in `.env.example`.
3. Add the domain in Vercel → Settings → Domains and point its DNS there. If `www` is the primary domain, set `NEXT_PUBLIC_SITE_URL` to the `www` address.

## Where results go

On submit, the backend (`app/services/agent_career_service.py`):

- emails the contact details and every answer to the `QUESTIONNAIRE_LEAD_EMAIL` inboxes; replying goes to the agent
- saves the lead in the shared submissions table as `agent_career`, so it appears in the academy admin's Quiz leads table and the Real Geeks CSV
- emails the agent a copy if `QUESTIONNAIRE_SEND_USER_EMAIL` is on

Nothing is sent until the agent submits the last step. If a lead can be neither saved nor emailed, the agent sees an error and can retry.

Emails come from `SELLER_EMAIL_FROM` (or `EMAIL_FROM`) until `CAREER_CHECKUP_EMAIL_FROM` is set. Verify the new domain in SES before setting it.

## Changing questions

Questions, answer options, and result rules are in `app/services/agent_career_service.py`. The rules match on option text, so update both together. "2026" and "2027" appear in that file, the email templates, and this site's copy.
