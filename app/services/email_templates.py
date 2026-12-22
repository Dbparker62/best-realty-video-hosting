"""
Edit this file to change email wording, subject lines, and HTML styling.

Variables in {braces} are filled in automatically — keep the names as-is.
Placeholders available per template are listed in each function docstring.
"""

from html import escape

from app.config import CAREER_CHECKUP_URL, FRONTEND_URL, SELLER_FRONTEND_URL


def _e(value: object) -> str:
    """Escape HTML in dynamic values."""
    return escape(str(value if value is not None else ""))


def _phone_html(phone: str | None) -> str:
    """Tap-to-call link for a lead's phone, or a placeholder when blank."""
    if not phone:
        return '<span style="color: #777;">Not provided</span>'
    digits = "".join(ch for ch in phone if ch.isdigit() or ch == "+")
    return f'<a href="tel:{_e(digits)}">{_e(phone)}</a>'


# ---------------------------------------------------------------------------
# Branding — change these once; used across all emails
# ---------------------------------------------------------------------------

BRAND_NAME = "Best School of Real Estate"
BRAND_TAGLINE = "New Jersey real estate pre-licensing education"
BRAND_COLOR = "#d22f25"  # school site red: headings, header band
BRAND_COLOR_DARK = "#a8231b"  # gradient end in the results-email header
BRAND_ACCENT = "#d22f25"  # buttons and accent stripe
EMAIL_BG = "#f4f1f1"  # page background behind the email card
# Hosted on the website; shown at the top of the results emails.
LOGO_URL = f"{FRONTEND_URL.rstrip('/')}/school-logo-red.jpg"


# ---------------------------------------------------------------------------
# Purchase confirmation (sent after every checkout)
# ---------------------------------------------------------------------------


def purchase_confirmation_subject(*, course_title: str) -> str:
    return f"Purchase confirmed — {course_title}"


def purchase_confirmation_text(
    *,
    course_title: str,
    amount_display: str,
    session_id: str,
    my_courses_url: str,
    course_url: str,
    support_email: str,
) -> str:
    return f"""Hi,

Thank you for your purchase!

Course: {course_title}
Amount paid: {amount_display}
Order reference: {session_id}

Start learning: {my_courses_url}
View course: {course_url}

Questions? Reply to this email or contact {support_email}.

— {BRAND_NAME}
"""


def purchase_confirmation_html(
    *,
    course_title: str,
    amount_display: str,
    session_id: str,
    my_courses_url: str,
    course_url: str,
    support_email: str,
) -> str:
    return f"""<!DOCTYPE html>
<html>
<body style="font-family: Arial, sans-serif; line-height: 1.6; color: #111;">
  <h2 style="color: {BRAND_COLOR};">Purchase confirmed</h2>
  <p>Thank you for your purchase. Your course is ready to watch.</p>
  <table style="margin: 16px 0; border-collapse: collapse;">
    <tr><td style="padding: 4px 12px 4px 0;"><strong>Course</strong></td><td>{_e(course_title)}</td></tr>
    <tr><td style="padding: 4px 12px 4px 0;"><strong>Amount</strong></td><td>{_e(amount_display)}</td></tr>
    <tr><td style="padding: 4px 12px 4px 0;"><strong>Order</strong></td><td style="font-size: 12px;">{_e(session_id)}</td></tr>
  </table>
  <p>
    <a href="{_e(my_courses_url)}" style="display: inline-block; background: {BRAND_COLOR}; color: #fff; padding: 12px 24px; text-decoration: none; border-radius: 6px;">Go to My Courses</a>
  </p>
  <p style="font-size: 14px; color: #555;">
    <a href="{_e(course_url)}">Open course page</a>
  </p>
  <p style="font-size: 13px; color: #777;">Questions? {_e(support_email)}</p>
</body>
</html>"""


# ---------------------------------------------------------------------------
# Welcome email (first purchase only)
# ---------------------------------------------------------------------------


def welcome_subject() -> str:
    return f"Welcome to {BRAND_NAME}"


def welcome_text(
    *,
    course_title: str,
    my_courses_url: str,
    support_email: str,
) -> str:
    return f"""Hi,

Welcome to {BRAND_NAME} — we're glad you're here.

You now have lifetime access to {course_title}. Sign in anytime to watch lessons, track your progress, and pick up where you left off.

Start learning: {my_courses_url}

Tips:
• Use the same email you signed up with to log in
• Visit My Courses to see everything you've purchased
• Mark lessons complete as you go to track progress

Questions? {support_email}

— {BRAND_NAME}
"""


def welcome_html(
    *,
    course_title: str,
    my_courses_url: str,
    support_email: str,
) -> str:
    return f"""<!DOCTYPE html>
<html>
<body style="font-family: Arial, sans-serif; line-height: 1.6; color: #111;">
  <h2 style="color: {BRAND_COLOR};">Welcome to {BRAND_NAME}</h2>
  <p>We're excited to have you. Your account is active and <strong>{_e(course_title)}</strong> is ready.</p>
  <ul>
    <li>Lifetime access to your course</li>
    <li>Progress tracking across lessons</li>
    <li>Continue watching from any device</li>
  </ul>
  <p>
    <a href="{_e(my_courses_url)}" style="display: inline-block; background: {BRAND_COLOR}; color: #fff; padding: 12px 24px; text-decoration: none; border-radius: 6px;">Go to My Courses</a>
  </p>
  <p style="font-size: 13px; color: #777;">Need help? {_e(support_email)}</p>
</body>
</html>"""


# ---------------------------------------------------------------------------
# Questionnaire readiness score (sent when someone completes the quiz)
# ---------------------------------------------------------------------------


def format_breakdown_text(breakdown: list[dict]) -> str:
    return "\n".join(
        f"• {row.get('prompt', 'Question')}: {row.get('selected_label', '')}"
        for row in breakdown
    )


def format_breakdown_html(breakdown: list[dict]) -> str:
    return "".join(
        f"<li><strong>{_e(row.get('prompt', 'Question'))}</strong><br/>"
        f"{_e(row.get('selected_label', ''))}</li>"
        for row in breakdown
    )


def format_breakdown_rows_html(breakdown: list[dict]) -> str:
    """Answer rows for the styled results emails (question small, answer bold)."""
    return "".join(
        f'<tr><td style="padding: 12px 0; border-bottom: 1px solid #e5e9f0;">'
        f'<div style="font-size: 13px; color: #64748b; line-height: 1.4;">{_e(row.get("prompt", "Question"))}</div>'
        f'<div style="font-size: 15px; color: #0f172a; font-weight: bold; line-height: 1.5; padding-top: 2px;">'
        f'{_e(row.get("selected_label", ""))}</div></td></tr>'
        for row in breakdown
    )


def _results_email_html(
    *,
    heading: str,
    subheading: str,
    name: str,
    result_title: str,
    summary: str,
    roadmap: str,
    breakdown_rows_html: str,
    cta_url: str,
    cta_label: str,
    support_email: str,
    footer_note: str,
    brand_name: str = BRAND_NAME,
    brand_tagline: str = BRAND_TAGLINE,
    site_url: str = FRONTEND_URL,
    logo_url: str | None = LOGO_URL,
) -> str:
    """
    Shared layout for the quiz results emails sent to quiz takers.
    Table-based with inline styles so it renders the same in Gmail, Outlook and phones.
    """
    support_line = f" or write to {_e(support_email)}" if support_email else ""
    roadmap_html = _e(roadmap).replace("\n", "<br/>")
    font = "Arial, Helvetica, sans-serif"
    brand_header = (
        f'<img src="{_e(logo_url)}" width="140" alt="{_e(brand_name)}" '
        f'style="display: block; width: 140px; max-width: 140px; height: auto; border: 0;" />'
        if logo_url else
        f'<span style="font-family: {font}; font-size: 24px; font-weight: bold; color: {BRAND_COLOR};">{_e(brand_name)}</span>'
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <meta name="x-apple-disable-message-reformatting" />
  <title>{_e(heading)}</title>
</head>
<body style="margin: 0; padding: 0; background: {EMAIL_BG}; -webkit-text-size-adjust: 100%;">
  <!-- Inbox preview text -->
  <div style="display: none; max-height: 0; overflow: hidden; opacity: 0;">Your result: {_e(result_title)}. {_e(summary)}</div>
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background: {EMAIL_BG};">
    <tr>
      <td align="center" style="padding: 32px 12px;">
        <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="max-width: 600px; font-family: {font};">


          <!-- Card -->
          <tr>
            <td style="background: #ffffff; border-radius: 16px; overflow: hidden; box-shadow: 0 4px 24px rgba(48, 48, 48, 0.08);">
              <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">

                <!-- Logo -->
                <tr>
                  <td align="center" style="padding: 22px 28px 18px; background: #ffffff; border-radius: 16px 16px 0 0;">
                    <a href="{_e(site_url)}" target="_blank" style="text-decoration: none;">
                      {brand_header}
                    </a>
                  </td>
                </tr>

                <!-- Hero -->
                <tr>
                  <td align="center" bgcolor="{BRAND_COLOR}" style="background: {BRAND_COLOR}; background-image: linear-gradient(135deg, {BRAND_COLOR} 0%, {BRAND_COLOR_DARK} 100%); padding: 36px 28px;">
                    <div style="font-size: 13px; color: #fde2df; text-transform: uppercase; letter-spacing: 1.5px; font-weight: bold;">{_e(heading)}</div>
                    <div style="font-size: 15px; color: #fff1ef; padding-top: 6px;">{_e(subheading)}</div>
                    <div style="font-size: 28px; line-height: 1.25; color: #ffffff; font-weight: bold; padding-top: 18px;">{_e(result_title)}</div>
                  </td>
                </tr>

                <!-- Body -->
                <tr>
                  <td style="padding: 32px 28px 8px; color: #0f172a; font-size: 15px; line-height: 1.6;">
                    <p style="margin: 0 0 12px;">Hi {_e(name)},</p>
                    <p style="margin: 0 0 24px; font-size: 17px; font-weight: bold; color: #0f172a;">{_e(summary)}</p>

                    <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
                      <tr>
                        <td style="background: #f8f3f4; border-left: 4px solid {BRAND_ACCENT}; border-radius: 8px; padding: 18px 20px; font-size: 15px; line-height: 1.65; color: #1e293b;">
                          {roadmap_html}
                        </td>
                      </tr>
                    </table>

                    <!-- CTA -->
                    <table role="presentation" cellpadding="0" cellspacing="0" border="0" align="center" style="margin: 28px auto;">
                      <tr>
                        <td align="center" bgcolor="{BRAND_ACCENT}" style="border-radius: 10px; background: {BRAND_ACCENT};">
                          <a href="{_e(cta_url)}" target="_blank" style="display: inline-block; padding: 14px 32px; font-family: {font}; font-size: 16px; font-weight: bold; color: #ffffff; text-decoration: none; border-radius: 10px;">{_e(cta_label)} &rarr;</a>
                        </td>
                      </tr>
                    </table>

                    <div style="font-size: 13px; font-weight: bold; color: #64748b; text-transform: uppercase; letter-spacing: 1px; padding-top: 4px;">Your answers</div>
                    <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin-top: 4px;">
                      {breakdown_rows_html}
                    </table>
                  </td>
                </tr>

                <!-- Sign-off -->
                <tr>
                  <td style="padding: 20px 28px 32px; font-size: 14px; line-height: 1.6; color: #475569;">
                    Questions? Just reply to this email{support_line}.
                    <div style="padding-top: 12px; color: #0f172a; font-weight: bold;">&mdash; {_e(brand_name)}</div>
                    <div style="font-size: 13px; color: #64748b;">{_e(brand_tagline)}</div>
                  </td>
                </tr>

              </table>
            </td>
          </tr>

          <!-- Footer -->
          <tr>
            <td align="center" style="padding: 20px 16px 0; font-size: 12px; line-height: 1.5; color: #94a3b8;">
              {_e(footer_note)}
            </td>
          </tr>

        </table>
      </td>
    </tr>
  </table>
</body>
</html>"""


def questionnaire_score_subject(*, career_path_title: str) -> str:
    return f"Your license quiz results — {career_path_title}"


def questionnaire_score_text(
    *,
    name: str,
    readiness_label: str,
    career_path_title: str,
    roadmap: str,
    breakdown_lines: str,
    courses_url: str,
    support_email: str,
) -> str:
    return f"""Hi {name},

Thanks for taking the {BRAND_NAME} license quiz.

Your result: {career_path_title}
{readiness_label}

Your next steps:
{roadmap}

Your answers:
{breakdown_lines}

Course details: {courses_url}

Questions? Just reply to this email{f" or write to {support_email}" if support_email else ""}.

— {BRAND_NAME}
{BRAND_TAGLINE}

You're receiving this because you took our career quiz and asked for your results.
"""


def questionnaire_score_html(
    *,
    name: str,
    readiness_label: str,
    career_path_title: str,
    roadmap: str,
    breakdown_rows_html: str,
    courses_url: str,
    support_email: str,
) -> str:
    return _results_email_html(
        heading="Your License Quiz Results",
        subheading="Should you get your real estate license?",
        name=name,
        result_title=career_path_title,
        summary=readiness_label,
        roadmap=roadmap,
        breakdown_rows_html=breakdown_rows_html,
        cta_url=courses_url,
        cta_label="View Course Details",
        support_email=support_email,
        footer_note="You're receiving this because you took our career quiz and asked for your results.",
    )


# ---------------------------------------------------------------------------
# Questionnaire lead notification (sent to staff when someone completes quiz)
# ---------------------------------------------------------------------------


def questionnaire_lead_subject(*, name: str) -> str:
    return f"New career quiz lead: {name}"


def questionnaire_lead_text(
    *,
    name: str,
    email: str,
    phone: str | None,
    lead_source: str = "Direct / unknown",
    career_path_title: str,
    readiness_label: str,
    roadmap: str,
    breakdown_lines: str,
) -> str:
    return f"""A new lead completed the NJ real estate career quiz.

Name: {name}
Email: {email}
Phone: {phone or 'Not provided'}
Came from: {lead_source}
(Reply to this email to reach them directly.)

Career path: {career_path_title}
Summary: {readiness_label}

Roadmap shown to the lead:
{roadmap}

Their answers:
{breakdown_lines}
"""


def questionnaire_lead_html(
    *,
    name: str,
    email: str,
    phone: str | None,
    lead_source: str = "Direct / unknown",
    career_path_title: str,
    readiness_label: str,
    roadmap: str,
    breakdown_html: str,
) -> str:
    return f"""<!DOCTYPE html>
<html>
<body style="font-family: Arial, sans-serif; line-height: 1.6; color: #111;">
  <h2 style="color: {BRAND_COLOR};">New Career Quiz Lead</h2>
  <table style="margin: 16px 0; border-collapse: collapse;">
    <tr><td style="padding: 4px 12px 4px 0;"><strong>Name</strong></td><td>{_e(name)}</td></tr>
    <tr><td style="padding: 4px 12px 4px 0;"><strong>Email</strong></td><td><a href="mailto:{_e(email)}">{_e(email)}</a></td></tr>
    <tr><td style="padding: 4px 12px 4px 0;"><strong>Phone</strong></td><td>{_phone_html(phone)}</td></tr>
    <tr><td style="padding: 4px 12px 4px 0;"><strong>Came from</strong></td><td>{_e(lead_source)}</td></tr>
    <tr><td style="padding: 4px 12px 4px 0;"><strong>Career path</strong></td><td>{_e(career_path_title)}</td></tr>
  </table>
  <p><strong>{_e(readiness_label)}</strong></p>
  <p style="background: #f4f4f5; padding: 16px; border-radius: 8px;">{_e(roadmap)}</p>
  <h3 style="font-size: 16px;">Their answers</h3>
  <ul>{breakdown_html}</ul>
  <p style="font-size: 13px; color: #777;">Reply to this email to contact {_e(name)}.</p>
</body>
</html>"""


# ---------------------------------------------------------------------------
# Leadership questionnaire lead (Team vs Broker of Record)
# ---------------------------------------------------------------------------


def leadership_lead_subject(*, name: str) -> str:
    return f"New leadership quiz lead: {name}"


def leadership_lead_text(
    *,
    name: str,
    email: str,
    phone: str | None,
    lead_source: str = "Direct / unknown",
    outcome_title: str,
    outcome_summary: str,
    roadmap: str,
    breakdown_lines: str,
) -> str:
    return f"""A new lead completed the Team vs Broker of Record leadership quiz.

Name: {name}
Email: {email}
Phone: {phone or 'Not provided'}
Came from: {lead_source}
(Reply to this email to reach them directly.)

Recommended path: {outcome_title}
Summary: {outcome_summary}

Roadmap shown to the lead:
{roadmap}

Their answers:
{breakdown_lines}
"""


def leadership_lead_html(
    *,
    name: str,
    email: str,
    phone: str | None,
    lead_source: str = "Direct / unknown",
    outcome_title: str,
    outcome_summary: str,
    roadmap: str,
    breakdown_html: str,
) -> str:
    return f"""<!DOCTYPE html>
<html>
<body style="font-family: Arial, sans-serif; line-height: 1.6; color: #111;">
  <h2 style="color: {BRAND_COLOR};">New Leadership Quiz Lead</h2>
  <p style="font-size: 14px; color: #555;">Team vs Broker of Record assessment</p>
  <table style="margin: 16px 0; border-collapse: collapse;">
    <tr><td style="padding: 4px 12px 4px 0;"><strong>Name</strong></td><td>{_e(name)}</td></tr>
    <tr><td style="padding: 4px 12px 4px 0;"><strong>Email</strong></td><td><a href="mailto:{_e(email)}">{_e(email)}</a></td></tr>
    <tr><td style="padding: 4px 12px 4px 0;"><strong>Phone</strong></td><td>{_phone_html(phone)}</td></tr>
    <tr><td style="padding: 4px 12px 4px 0;"><strong>Came from</strong></td><td>{_e(lead_source)}</td></tr>
    <tr><td style="padding: 4px 12px 4px 0;"><strong>Outcome</strong></td><td>{_e(outcome_title)}</td></tr>
  </table>
  <p><strong>{_e(outcome_summary)}</strong></p>
  <p style="background: #f4f4f5; padding: 16px; border-radius: 8px;">{_e(roadmap)}</p>
  <h3 style="font-size: 16px;">Their answers</h3>
  <ul>{breakdown_html}</ul>
  <p style="font-size: 13px; color: #777;">Reply to this email to contact {_e(name)}.</p>
</body>
</html>"""


# ---------------------------------------------------------------------------
# Leadership results (sent to the person who took the Team vs Broker quiz)
# ---------------------------------------------------------------------------


def leadership_score_subject(*, outcome_title: str) -> str:
    return f"Your leadership results — {outcome_title}"


def leadership_score_text(
    *,
    name: str,
    outcome_title: str,
    outcome_summary: str,
    roadmap: str,
    breakdown_lines: str,
    school_url: str,
    support_email: str,
) -> str:
    return f"""Hi {name},

Thanks for taking the {BRAND_NAME} Team or Broker of Record assessment.

Your recommended path: {outcome_title}
{outcome_summary}

Your next steps:
{roadmap}

Your answers:
{breakdown_lines}

Learn more: {school_url}

Questions? Just reply to this email{f" or write to {support_email}" if support_email else ""}.

— {BRAND_NAME}
{BRAND_TAGLINE}
"""


def leadership_score_html(
    *,
    name: str,
    outcome_title: str,
    outcome_summary: str,
    roadmap: str,
    breakdown_rows_html: str,
    school_url: str,
    support_email: str,
) -> str:
    return _results_email_html(
        heading="Your Leadership Results",
        subheading="Team or Broker of Record assessment",
        name=name,
        result_title=outcome_title,
        summary=outcome_summary,
        roadmap=roadmap,
        breakdown_rows_html=breakdown_rows_html,
        cta_url=school_url,
        cta_label="View Our Online Broker Courses",
        support_email=support_email,
        footer_note="You're receiving this because you took the assessment and asked for your results.",
    )


# ---------------------------------------------------------------------------
# Contact form message (sent to staff; Reply-To is the sender)
# ---------------------------------------------------------------------------

CONTACT_SUBJECT_LABELS = {
    "general": "General Inquiry",
    "course": "Course Question",
    "technical": "Technical Support",
    "billing": "Billing / Payment",
    "refund": "Refund Request",
    "other": "Other",
}


def contact_message_subject(*, name: str, topic: str) -> str:
    return f"Website message ({topic}): {name}"


def contact_message_text(
    *,
    name: str,
    email: str,
    phone: str | None,
    topic: str,
    order_number: str | None,
    message: str,
    lead_source: str,
) -> str:
    return f"""New message from the website contact form.

Name: {name}
Email: {email}
Phone: {phone or "Not provided"}
Topic: {topic}
Order number: {order_number or "—"}
Came from: {lead_source}

Message:
{message}

Reply to this email to answer {name}.
"""


def contact_message_html(
    *,
    name: str,
    email: str,
    phone: str | None,
    topic: str,
    order_number: str | None,
    message: str,
    lead_source: str,
) -> str:
    message_html = _e(message).replace("\n", "<br/>")
    return f"""<!DOCTYPE html>
<html>
<body style="font-family: Arial, sans-serif; line-height: 1.6; color: #111;">
  <h2 style="color: {BRAND_COLOR};">New Website Message</h2>
  <table style="margin: 16px 0; border-collapse: collapse;">
    <tr><td style="padding: 4px 12px 4px 0;"><strong>Name</strong></td><td>{_e(name)}</td></tr>
    <tr><td style="padding: 4px 12px 4px 0;"><strong>Email</strong></td><td><a href="mailto:{_e(email)}">{_e(email)}</a></td></tr>
    <tr><td style="padding: 4px 12px 4px 0;"><strong>Phone</strong></td><td>{_phone_html(phone)}</td></tr>
    <tr><td style="padding: 4px 12px 4px 0;"><strong>Topic</strong></td><td>{_e(topic)}</td></tr>
    <tr><td style="padding: 4px 12px 4px 0;"><strong>Order number</strong></td><td>{_e(order_number or "—")}</td></tr>
    <tr><td style="padding: 4px 12px 4px 0;"><strong>Came from</strong></td><td>{_e(lead_source)}</td></tr>
  </table>
  <p style="background: #f4f4f5; padding: 16px; border-radius: 8px;">{message_html}</p>
  <p style="font-size: 13px; color: #777;">Reply to this email to answer {_e(name)}.</p>
</body>
</html>"""


# ---------------------------------------------------------------------------
# Home Sale Readiness quiz (seller results + staff lead)
# ---------------------------------------------------------------------------

CONTACT_PHONE = "(732) 266-3366"
CONTACT_PHONE_HREF = "tel:+17322663366"


def _numbered(items: list[str], limit: int = 3) -> tuple[list[str], int]:
    """Top `limit` items and how many more there are."""
    return items[:limit], max(0, len(items) - limit)


def home_sale_score_subject(*, score: int, label: str) -> str:
    return f"Your home sale readiness: {score}% ({label})"


def home_sale_score_text(*, report: dict, support_email: str) -> str:
    top, more = _numbered(report["priorities"])
    lines = "\n".join(f"{i}. {p}" for i, p in enumerate(top, 1)) or "Nothing major. You're in great shape."
    if more:
        lines += f"\n(+{more} more)"
    return f"""Hi {report['name']},

Thanks for taking the Best Realty Home Sale Readiness quiz.
Visit us: {SELLER_FRONTEND_URL}

Your readiness score: {report['score']}% ({report['label']})
{report['summary']}

Top priorities:
{lines}

{report['roadmap']}

Your answers:
{format_breakdown_text(report['breakdown'])}

Ready to talk about selling? Call {CONTACT_PHONE} or just reply to this email{f" ({support_email})" if support_email else ""}.

— Best Realty
"""


def _county_label(county: str | None) -> str:
    """Dropdown value to display text: "Middlesex" -> "Middlesex County"; "Other" -> "Other NJ county"."""
    if not county:
        return ""
    return "Other NJ county" if county == "Other" else f"{county} County"


def _home_location(report: dict) -> str:
    """e.g. "Edison, Middlesex County", "Edison", or "" when the seller skipped location."""
    town = report.get("town") or ""
    county = report.get("county") or ""
    if county and county != "Other":
        return f"{town}, {county} County" if town else f"{county} County"
    return town


def home_sale_score_html(*, report: dict, support_email: str) -> str:
    top, more = _numbered(report["priorities"])
    roadmap = (
        "Top priorities: "
        + ("; ".join(f"{i}. {p}" for i, p in enumerate(top, 1)) if top else "nothing major")
        + (f" (+{more} more)" if more else "")
        + f"\n\n{report['roadmap']}"
    )
    return _results_email_html(
        brand_name="Best Realty",
        brand_tagline="Helping New Jersey homeowners prepare to sell",
        site_url=SELLER_FRONTEND_URL,
        logo_url=None,
        heading="Your Home Sale Readiness",
        subheading=_home_location(report) or "New Jersey",
        name=report["name"],
        result_title=f"{report['score']}% · {report['label']}",
        summary=report["summary"],
        roadmap=roadmap,
        breakdown_rows_html=format_breakdown_rows_html(report["breakdown"]),
        cta_url=CONTACT_PHONE_HREF,
        cta_label=f"Call {CONTACT_PHONE}",
        support_email=support_email,
        footer_note="You're receiving this because you took our Home Sale Readiness quiz and asked for your results.",
    )


def home_sale_lead_subject(*, report: dict) -> str:
    where = f" ({report['town']})" if report.get("town") else ""
    return f"New seller lead: {report['name']}{where} · {report['score']}% {report['label']}"


def _home_sale_rows(report: dict, lead_source: str) -> list[tuple[str, str]]:
    top, more = _numbered(report["priorities"])
    priorities = "\n".join(f"{i}. {p}" for i, p in enumerate(top, 1)) or "None"
    if more:
        priorities += f"\n(+{more} more)"
    return [
        ("Client name", report["name"]),
        ("Email", report["email"]),
        ("Phone", report["phone"] or "Not provided"),
        ("County", _county_label(report.get("county")) or "Not provided"),
        ("Town", report.get("town") or "Not provided"),
        ("Listing timing", report["timing"]),
        ("Readiness score", f"{report['score']}% ({report['label']})"),
        ("Top priorities", priorities),
        ("Negotiation plan", "\n".join(report["negotiation"]) or "Nothing flagged"),
        ("Came from", lead_source),
    ]


def home_sale_lead_text(*, report: dict, lead_source: str) -> str:
    rows = "\n".join(f"{k}\n{v}\n" for k, v in _home_sale_rows(report, lead_source))
    answers = "\n".join(f"{b['prompt']} {b['selected_label']}" for b in report["breakdown"])
    return f"""A new seller completed the Home Sale Readiness quiz.

{rows}
All answers
{answers}

Reply to this email to contact {report['name']}.
"""


def home_sale_lead_html(*, report: dict, lead_source: str) -> str:
    rows = ""
    for key, value in _home_sale_rows(report, lead_source):
        if key == "Phone" and report["phone"]:
            cell = _phone_html(report["phone"])
        elif key == "Email":
            cell = f'<a href="mailto:{_e(value)}">{_e(value)}</a>'
        else:
            cell = _e(value).replace("\n", "<br/>")
        rows += (
            f'<tr><td style="padding: 6px 14px 6px 0; vertical-align: top; white-space: nowrap;"><strong>{_e(key)}</strong></td>'
            f'<td style="padding: 6px 0; vertical-align: top;">{cell}</td></tr>'
        )
    answers = "".join(
        f'<tr><td style="padding: 5px 14px 5px 0; vertical-align: top; color: #555;">{_e(b["prompt"])}</td>'
        f'<td style="padding: 5px 0; vertical-align: top;"><strong>{_e(b["selected_label"])}</strong></td></tr>'
        for b in report["breakdown"]
    )
    return f"""<!DOCTYPE html>
<html>
<body style="font-family: Arial, sans-serif; line-height: 1.5; color: #111;">
  <h2 style="color: {BRAND_COLOR};">New Seller Lead: Home Sale Readiness</h2>
  <table style="margin: 16px 0; border-collapse: collapse;">{rows}</table>
  <h3 style="font-size: 16px; color: {BRAND_COLOR};">All answers</h3>
  <table style="border-collapse: collapse; font-size: 14px;">{answers}</table>
  <p style="font-size: 13px; color: #777;">Reply to this email to contact {_e(report['name'])}.</p>
</body>
</html>"""


# ---------------------------------------------------------------------------
# Agent career assessment (results to the agent + staff recruiting lead)
# ---------------------------------------------------------------------------

BRUCE_PHONE = "908-202-5738"
BRUCE_PHONE_HREF = "tel:+19082025738"
AGENT_CAREER_DISCLAIMER = (
    "This is a self-reflection tool, not a validated prediction of sales or income. "
    "No brokerage can guarantee production."
)


def _agent_career_metrics(report: dict) -> str:
    """Answered metrics only, e.g. "2026 closings to date: 5 · 2027 closing goal: 12"."""
    return " · ".join(f"{m['label']}: {m['value']}" for m in report["metrics"] if m["value"] is not None)


def agent_career_results_subject() -> str:
    return "Your 2027 real estate career assessment"


def agent_career_results_text(*, report: dict, support_email: str) -> str:
    metrics = _agent_career_metrics(report)
    insights = "\n".join(f"• {i}" for i in report["insights"])
    return f"""Hi {report['name']},

Thanks for taking the 2027 Career Assessment.
{CAREER_CHECKUP_URL}

{report['headline']}
{metrics}

Areas to explore:
{insights}

Your answers:
{format_breakdown_text(report['breakdown'])}

Want to talk it through? Call Bruce Parker, Broker-Owner, at {BRUCE_PHONE} or just reply to this email{f" ({support_email})" if support_email else ""}. There is no obligation to change offices.

{AGENT_CAREER_DISCLAIMER}

— Best Realty LLC
"""


def agent_career_results_html(*, report: dict, support_email: str) -> str:
    return _results_email_html(
        brand_name="Best Realty LLC",
        brand_tagline="Highland Park, New Jersey",
        site_url=CAREER_CHECKUP_URL,
        logo_url=None,
        heading="2027 Career Assessment",
        subheading="Your personal career review",
        name=report["name"],
        result_title=report["headline"],
        summary=_agent_career_metrics(report) or "Here is your personal career review.",
        roadmap="Areas to explore\n\n" + "\n\n".join(report["insights"]),
        breakdown_rows_html=format_breakdown_rows_html(report["breakdown"]),
        cta_url=BRUCE_PHONE_HREF,
        cta_label=f"Call Bruce: {BRUCE_PHONE}",
        support_email=support_email,
        footer_note=(
            "You're receiving this because you took our career assessment and asked for your results. "
            + AGENT_CAREER_DISCLAIMER
        ),
    )


def agent_career_lead_subject(*, report: dict) -> str:
    return f"New agent lead: {report['name']} · Open to another brokerage: {report['answers']['explore']}"


def _agent_career_rows(report: dict, lead_source: str) -> list[tuple[str, str]]:
    answers = report["answers"]
    gap = next(m["value"] for m in report["metrics"] if m["label"] == "Additional closings needed")
    return [
        ("Agent name", report["name"]),
        ("Email", report["email"]),
        ("Phone", report["phone"] or "Not provided"),
        ("Open to another brokerage", answers["explore"]),
        ("Would choose current company again", answers["choose_again"]),
        ("Licensed", answers["licensed"]),
        ("2026 closings to date", answers["closings_2026"]),
        ("2027 closing goal", answers["goal_closings"]),
        ("Additional closings needed", "Not available" if gap is None else str(gap)),
        ("2027 income goal", answers["goal_income"]),
        ("Areas to explore", "\n".join(report["insights"])),
        ("Came from", lead_source),
    ]


def agent_career_lead_text(*, report: dict, lead_source: str) -> str:
    rows = "\n".join(f"{k}\n{v}\n" for k, v in _agent_career_rows(report, lead_source))
    return f"""An agent completed the 2027 Career Assessment.

{rows}
All answers
{format_breakdown_text(report['breakdown'])}

Reply to this email to contact {report['name']}.
"""


def agent_career_lead_html(*, report: dict, lead_source: str) -> str:
    rows = ""
    for key, value in _agent_career_rows(report, lead_source):
        if key == "Phone" and report["phone"]:
            cell = _phone_html(report["phone"])
        elif key == "Email":
            cell = f'<a href="mailto:{_e(value)}">{_e(value)}</a>'
        else:
            cell = _e(value).replace("\n", "<br/>")
        rows += (
            f'<tr><td style="padding: 6px 14px 6px 0; vertical-align: top;"><strong>{_e(key)}</strong></td>'
            f'<td style="padding: 6px 0; vertical-align: top;">{cell}</td></tr>'
        )
    return f"""<!DOCTYPE html>
<html>
<body style="font-family: Arial, sans-serif; line-height: 1.5; color: #111;">
  <h2 style="color: {BRAND_COLOR};">New Agent Lead: 2027 Career Assessment</h2>
  <table style="margin: 16px 0; border-collapse: collapse;">{rows}</table>
  <h3 style="font-size: 16px; color: {BRAND_COLOR};">All answers</h3>
  <ul style="font-size: 14px;">{format_breakdown_html(report['breakdown'])}</ul>
  <p style="font-size: 13px; color: #777;">Reply to this email to contact {_e(report['name'])}.</p>
</body>
</html>"""


# ---------------------------------------------------------------------------
# Continuing education questionnaire (recommendations to the agent + staff lead)
# ---------------------------------------------------------------------------


def _continuing_education_courses(report: dict) -> str:
    return "\n\n".join(f"{c['title']}\n{c['description']}" for c in report["courses"])


def continuing_education_results_subject() -> str:
    return "Your continuing education class recommendations"


def continuing_education_results_text(*, report: dict, courses_url: str, support_email: str) -> str:
    return f"""Hi {report['first_name']},

Thanks for completing the {BRAND_NAME} continuing education questionnaire.

{report['summary']}

{_continuing_education_courses(report)}

Your answers:
{format_breakdown_text(report['breakdown'])}

About continuing education: {courses_url}

Want class dates or have a question? Just reply to this email{f" or write to {support_email}" if support_email else ""}.

— {BRAND_NAME}
"""


def continuing_education_results_html(*, report: dict, courses_url: str, support_email: str) -> str:
    count = len(report["courses"])
    return _results_email_html(
        brand_tagline="New Jersey real estate education",
        heading="Your Course Recommendations",
        subheading="Continuing Education and Career Development",
        name=report["first_name"],
        result_title=f"{count} {'class' if count == 1 else 'classes'} for you",
        summary=report["summary"],
        roadmap=_continuing_education_courses(report),
        breakdown_rows_html=format_breakdown_rows_html(report["breakdown"]),
        cta_url=courses_url,
        cta_label="View Continuing Education",
        support_email=support_email,
        footer_note=(
            "You're receiving this because you completed our continuing education questionnaire "
            "and asked for your recommendations."
        ),
    )


def continuing_education_lead_subject(*, report: dict) -> str:
    tags = ", ".join(t.removeprefix("CE: ") for t in report["tags"]) or "no class selected"
    return f"New continuing education lead: {report['name']} · {tags}"


def _continuing_education_rows(report: dict) -> list[tuple[str, str]]:
    answers = report["answers"]
    return [
        ("Agent name", report["name"]),
        ("Email", report["email"]),
        ("Phone", report["phone"] or "Not provided"),
        ("Current brokerage", report["brokerage"] or "Not provided"),
        ("Tags", ", ".join(report["tags"]) or "None"),
        ("Recommended classes", "\n".join(c["title"] for c in report["courses"])),
        ("Wants to attend", answers["timing"]),
        ("Preferred format", answers["format"]),
        ("CE completed", answers["ce_progress"]),
        ("Marketing emails OK", "Yes" if report["email_consent"] else "No"),
        ("Marketing texts OK", "Yes" if report["sms_consent"] else "No"),
        ("Came from", f"{report['lead_channel']} ({report['lead_source']})"),
    ]


def continuing_education_lead_text(*, report: dict) -> str:
    rows = "\n".join(f"{k}\n{v}\n" for k, v in _continuing_education_rows(report))
    return f"""An agent completed the continuing education questionnaire.

{rows}
All answers
{format_breakdown_text(report['breakdown'])}

Reply to this email to contact {report['name']}.
"""


def continuing_education_lead_html(*, report: dict) -> str:
    rows = ""
    for key, value in _continuing_education_rows(report):
        if key == "Phone":
            cell = _phone_html(report["phone"])
        elif key == "Email":
            cell = f'<a href="mailto:{_e(value)}">{_e(value)}</a>'
        else:
            cell = _e(value).replace("\n", "<br/>")
        rows += (
            f'<tr><td style="padding: 6px 14px 6px 0; vertical-align: top;"><strong>{_e(key)}</strong></td>'
            f'<td style="padding: 6px 0; vertical-align: top;">{cell}</td></tr>'
        )
    return f"""<!DOCTYPE html>
<html>
<body style="font-family: Arial, sans-serif; line-height: 1.5; color: #111;">
  <h2 style="color: {BRAND_COLOR};">New Agent Lead: Continuing Education</h2>
  <table style="margin: 16px 0; border-collapse: collapse;">{rows}</table>
  <h3 style="font-size: 16px; color: {BRAND_COLOR};">All answers</h3>
  <ul style="font-size: 14px;">{format_breakdown_html(report['breakdown'])}</ul>
  <p style="font-size: 13px; color: #777;">Reply to this email to contact {_e(report['name'])}.</p>
</body>
</html>"""
