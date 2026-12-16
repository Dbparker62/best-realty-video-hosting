export const SITE_URL = (process.env.NEXT_PUBLIC_SITE_URL ?? "https://realestatecareercheckup.com").replace(/\/$/, "")
export const COMPANY = "Best Realty LLC"
export const SITE_TITLE = "2027 Real Estate Career Assessment | Best Realty"
export const SITE_DESCRIPTION =
  "Free career assessment for licensed real estate agents. Review your production, lead sources, brokerage support and 2027 goals, and get an immediate personal summary."
export const BRUCE_PHONE = "908-202-5738"
export const BRUCE_PHONE_HREF = "tel:+19082025738"
export const CONTACT_EMAIL = "bruceparkerteam@gmail.com"
export const CONTACT_ADDRESS = "42 Woodbridge Avenue, Highland Park, NJ 08904"

/**
 * The wording of the required "you may contact me" checkbox. It is sent with each
 * submission and saved with the lead as the record of what the person agreed to.
 */
export const CONTACT_CONSENT_TEXT =
  `I agree that ${COMPANY} may contact me about my results and career opportunities ` +
  "by phone, text message, or email, including by automated calls or texts. Consent is not a " +
  "condition of any purchase. Message and data rates may apply. Reply STOP to opt out of texts."
