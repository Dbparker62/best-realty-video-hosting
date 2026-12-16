"""2027 Career Assessment for licensed agents (realestatecareercheckup.com).

Unlike the other quizzes nothing is scored: answers become a personal review plus a
recruiting lead for the Bruce Parker Team. Any question can be skipped.
"""

import logging
from datetime import datetime, timezone
from uuid import uuid4

from botocore.exceptions import ClientError

from app.config import QUESTIONNAIRE_SEND_USER_EMAIL
from app.services.email_service import (
    send_agent_career_lead_notification_email,
    send_agent_career_results_email,
)
from app.services.lead_consent import answer_summary, consent_fields
from app.utils.attribution import lead_source_label
from app.utils.database import questionnaire_submissions_table
from app.utils.dynamodb import sanitize_item
from app.utils.error import bad_request, service_unavailable

logger = logging.getLogger(__name__)

QUIZ_TYPE = "agent_career"
SKIPPED = "Skipped"
MAX_NUMBER = 100_000_000
NO_LEAD_SOURCE = "I have no consistent lead source"

PRODUCTION = "Production"
LEADS = "Lead generation"
SUPPORT = "Brokerage support"
FUTURE = "Your future"
NEXT_STEP = "Your next step"


def _choice(qid: str, category: str, prompt: str, options: list[str], *, multi: bool = False) -> dict:
    return {
        "id": qid,
        "category": category,
        "prompt": prompt,
        "kind": "multi" if multi else "single",
        "options": options,
    }


def _number(
    qid: str,
    category: str,
    prompt: str,
    *,
    minimum: int = 0,
    maximum: int = MAX_NUMBER,
    placeholder: str = "Enter a number",
    money: bool = False,
) -> dict:
    return {
        "id": qid,
        "category": category,
        "prompt": prompt,
        "kind": "number",
        "options": [],
        "min": minimum,
        "max": maximum,
        "placeholder": placeholder,
        "money": money,
    }


# Option text is also the saved answer, so _insights() and the lead email match on it.
QUESTIONS: list[dict] = [
    _choice("licensed", PRODUCTION, "How long have you been licensed?",
            ["Less than 1 year", "1–3 years", "4–7 years", "8–15 years", "More than 15 years"]),
    _number("closings_2026", PRODUCTION, "How many transactions have you closed in 2026 to date?"),
    _number("best_year", PRODUCTION, "What was your best year in real estate?",
            minimum=1900, maximum=2026, placeholder="Enter year"),
    _number("best_year_closings", PRODUCTION, "How many transactions did you close in your best year?"),
    _choice("occupation", PRODUCTION, "Is real estate your full-time or part-time occupation?",
            ["Full-time", "Part-time", "Currently inactive"]),
    _choice("team", PRODUCTION, "Do you work on a team or independently?",
            ["On a team", "Independently", "Team leader"]),
    _choice("lead_sources", LEADS, "Where do your potential buyer and seller leads come from?",
            ["Sphere and referrals", "Brokerage or team", "Paid internet leads", "Open houses",
             "Prospecting and social media", "Other", NO_LEAD_SOURCE], multi=True),
    _choice("lead_spend", LEADS, "How much do you spend monthly on lead generation?",
            ["$0", "$1–$100", "$101–$300", "$301–$500", "$501–$1,000", "Over $1,000"]),
    _choice("broker_leads", LEADS, "Does your brokerage provide usable leads?",
            ["Regularly", "Occasionally", "Rarely", "Never"]),
    _number("listings_2026", LEADS, "How many listings did you personally obtain in 2026 to date?"),
    _choice("business_mix", LEADS, "Where does most of your business come from?",
            ["Buyers", "Sellers", "About equally", "No consistent business"]),
    _choice("commission", SUPPORT, "How satisfied are you with your net commission after expenses?",
            ["Very satisfied", "Somewhat satisfied", "Somewhat dissatisfied", "Very dissatisfied"]),
    _choice("fees", SUPPORT, "What are your monthly brokerage and technology fees?",
            ["$0", "$1–$100", "$101–$300", "$301–$500", "Over $500", "Not sure"]),
    _choice("broker_help", SUPPORT, "When did your broker last actively help you obtain a transaction?",
            ["Within 30 days", "Within 6 months", "More than 6 months ago", "Never",
             "I prefer to work independently"]),
    _choice("growth_plan", SUPPORT, "Do you have a written growth plan developed with your broker?",
            ["Yes, with regular reviews", "Yes, but rarely reviewed", "No", "I do not need one"]),
    _choice("coaching", SUPPORT, "Do you get the individual coaching you need?",
            ["Consistently", "Sometimes", "Rarely", "Never", "I do not need coaching"]),
    _choice("skills", FUTURE, "What new skills would you like to learn?",
            ["Obtaining listings", "Lead conversion", "Negotiation", "Social media and video",
             "AI and technology", "Estates and distressed properties",
             "Commercial or investment sales", "Time management", "Other"], multi=True),
    _number("goal_closings", FUTURE, "How many transactions would you like to close in 2027?"),
    _number("goal_income", FUTURE, "What is your personal real estate income goal for 2027?", money=True),
    _choice("goal_impact", FUTURE, "What would reaching your goals change in your life?",
            ["More financial security", "More time with family", "Pay off debt or save for retirement",
             "Leave another job", "Build a team or business", "Other"], multi=True),
    _choice("outlook", NEXT_STEP,
            "If nothing changes in your business, do you expect 2027 to be better than 2026?",
            ["Definitely", "Probably", "Not sure", "Probably not"]),
    _choice("choose_again", NEXT_STEP,
            "If you were choosing a brokerage today, would you choose your current company again?",
            ["Definitely", "Probably", "Not sure", "Probably not", "Definitely not"]),
    _choice("explore", NEXT_STEP,
            "Would you explore another brokerage if it could help you reach your goals?",
            ["Yes", "Possibly", "Not at this time"]),
]


def list_questions() -> list[dict]:
    return [
        {
            "id": q["id"],
            "category": q["category"],
            "prompt": q["prompt"],
            "kind": q["kind"],
            "options": q["options"],
            "min": q.get("min"),
            "max": q.get("max"),
            "placeholder": q.get("placeholder"),
        }
        for q in QUESTIONS
    ]


def _parse_answers(answers: list[dict]) -> dict:
    """Validated answers by question id: int for numbers, list of option labels otherwise."""
    questions = {q["id"]: q for q in QUESTIONS}
    parsed: dict[str, int | list[str]] = {}
    for answer in answers:
        qid = answer.get("question_id")
        question = questions.get(qid)
        if not question:
            continue
        if question["kind"] == "number":
            value = answer.get("number")
            if value is None:
                continue
            if not question["min"] <= value <= question["max"]:
                bad_request(
                    "INVALID_ANSWER",
                    f"Please enter a number from {question['min']} to {question['max']} for: {question['prompt']}",
                    {"question_id": qid},
                )
            parsed[qid] = value
            continue
        selected = answer.get("selected") or []
        if not selected:
            continue
        if any(s not in question["options"] for s in selected) or (
            question["kind"] == "single" and len(selected) != 1
        ):
            bad_request("INVALID_ANSWER", f"Invalid answer for: {question['prompt']}", {"question_id": qid})
        # Listed order, without repeats.
        parsed[qid] = [o for o in question["options"] if o in selected]
    return parsed


def _answer_text(question: dict, value: int | list[str] | None) -> str:
    if value is None:
        return SKIPPED
    if isinstance(value, list):
        return ", ".join(value)
    return f"${value:,}" if question.get("money") else str(value)


def _insights(parsed: dict, gap: int | None) -> list[str]:
    def chose(qid: str, *options: str) -> bool:
        return any(o in options for o in parsed.get(qid, []))

    out: list[str] = []
    if gap:
        closings = "closing" if gap == 1 else "closings"
        out.append(
            f"You need {gap} additional {closings} compared with your 2026 production to date to reach "
            "your stated 2027 goal. Identify a repeatable lead and conversion plan."
        )
    if chose("broker_leads", "Rarely", "Never", "Occasionally") or chose("lead_sources", NO_LEAD_SOURCE):
        out.append(
            "Lead generation: explore reliable buyer and seller prospecting systems and the real cost "
            "of acquiring a client."
        )
    if chose("commission", "Somewhat dissatisfied", "Very dissatisfied"):
        out.append(
            "Profitability: compare net earnings after commission splits, fees and marketing costs, "
            "not just advertised splits."
        )
    if chose("coaching", "Rarely", "Never", "Sometimes") or chose(
        "growth_plan", "No", "Yes, but rarely reviewed"
    ):
        out.append(
            "Coaching: consider a written business plan with regular accountability and individual support."
        )
    if parsed.get("skills"):
        out.append("Skills you want to develop: " + ", ".join(parsed["skills"]) + ".")
    if chose("choose_again", "Not sure", "Probably not", "Definitely not"):
        out.append(
            "Brokerage fit: you expressed uncertainty about choosing your current office again. "
            "Compare options against your own priorities."
        )
    if not out:
        out.append(
            "Review the resources that already work for you and identify one practical improvement for "
            "2027. Staying with your current brokerage may be the right choice."
        )
    return out


def _review(answers: list[dict]) -> dict:
    parsed = _parse_answers(answers)
    current = parsed.get("closings_2026")
    goal = parsed.get("goal_closings")
    gap = max(0, goal - current) if current is not None and goal is not None else None
    breakdown = [
        {
            "question_id": q["id"],
            "prompt": q["prompt"],
            "selected_label": _answer_text(q, parsed.get(q["id"])),
        }
        for q in QUESTIONS
    ]
    return {
        "headline": (
            "Build a plan to close your production gap."
            if gap
            else "Make your next career decision with confidence."
        ),
        "metrics": [
            {"label": "2026 closings to date", "value": current},
            {"label": "2027 closing goal", "value": goal},
            {"label": "Additional closings needed", "value": gap},
            {"label": "Best-year closings", "value": parsed.get("best_year_closings")},
        ],
        "insights": _insights(parsed, gap),
        "breakdown": breakdown,
        "parsed": parsed,
    }


def submit(
    name: str,
    email: str,
    answers: list[dict],
    *,
    phone: str | None = None,
    attribution: dict | None = None,
    contact_consent: bool | None = None,
    consent_text: str | None = None,
) -> dict:
    name = (name or "").strip()
    email = (email or "").strip().lower()
    phone = (phone or "").strip() or None
    if not name:
        bad_request("NAME_REQUIRED", "Name is required")
    consent = consent_fields(contact_consent, consent_text)

    review = _review(answers)
    texts = {b["question_id"]: b["selected_label"] for b in review["breakdown"]}
    submission_id = str(uuid4())
    submission = {
        "id": submission_id,
        "quiz_type": QUIZ_TYPE,
        "name": name,
        "email": email,
        "phone": phone,
        "answers": review["parsed"],
        "explore_brokerage": texts["explore"],
        "closings_2026": texts["closings_2026"],
        "goal_closings": texts["goal_closings"],
        "insights": review["insights"],
        "answer_summary": answer_summary(review["breakdown"]),
        **consent,
        "attribution": attribution or None,
        "lead_source": lead_source_label(attribution),
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    saved = False
    if questionnaire_submissions_table is not None:
        try:
            questionnaire_submissions_table.put_item(Item=sanitize_item(submission))
            saved = True
        except ClientError as exc:
            logger.warning(
                "Could not save agent career submission: %s",
                exc.response.get("Error", {}).get("Message", exc),
            )

    report = {
        "name": name,
        "email": email,
        "phone": phone,
        "answers": texts,
        "headline": review["headline"],
        "metrics": review["metrics"],
        "insights": review["insights"],
        "breakdown": review["breakdown"],
    }
    lead_notification_sent = send_agent_career_lead_notification_email(report=report, attribution=attribution)
    if not saved and not lead_notification_sent:
        # Nobody on the team would ever see this lead, so let the agent retry.
        logger.error("Agent career lead lost: not saved and not emailed, id=%s", submission_id)
        service_unavailable(
            "LEAD_NOT_RECORDED", "We couldn't send your assessment. Please try again in a moment."
        )
    email_sent = False
    if QUESTIONNAIRE_SEND_USER_EMAIL:
        email_sent = send_agent_career_results_email(report=report)

    logger.info(
        "Agent career submit id=%s saved=%s source=%s lead_email_sent=%s user_email_sent=%s",
        submission_id, saved, submission["lead_source"], lead_notification_sent, email_sent,
    )
    return {
        "submission_id": submission_id,
        "name": name,
        "headline": review["headline"],
        "metrics": review["metrics"],
        "insights": review["insights"],
        "answers": answer_summary(review["breakdown"]),
        "email_sent": email_sent,
        "lead_notification_sent": lead_notification_sent,
    }
