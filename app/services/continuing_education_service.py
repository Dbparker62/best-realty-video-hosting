"""Continuing Education and Career Development questionnaire for licensed agents.

Nothing is scored. Answers become class recommendations for the agent, plus a lead
tagged with the classes they're interested in. Pick-one questions are required;
"select all that apply" and written questions can be skipped.
"""

import logging
from datetime import datetime, timezone
from uuid import uuid4

from botocore.exceptions import ClientError

from app.config import QUESTIONNAIRE_SEND_USER_EMAIL
from app.services.email_service import (
    send_continuing_education_lead_notification_email,
    send_continuing_education_results_email,
)
from app.services.lead_consent import CONSENT_TEXT_MAX, answer_summary
from app.utils.attribution import lead_channel, lead_source_label
from app.utils.database import questionnaire_submissions_table
from app.utils.dynamodb import sanitize_item
from app.utils.error import bad_request, service_unavailable

logger = logging.getLogger(__name__)

QUIZ_TYPE = "continuing_education"
SKIPPED = "Skipped"
OTHER = "other"

# The four classes: options of the "classes" question, and what gets recommended.
# `tag` is saved on the lead when the agent selects the class.
COURSES: list[dict] = [
    {
        "id": "listings",
        "tag": "CE: Listings",
        "title": "Listings — How to Get More Listings",
        "description": (
            "Learn prospecting techniques, develop listing opportunities and improve your "
            "listing presentations."
        ),
    },
    {
        "id": "contracts",
        "tag": "CE: Contracts",
        "title": "Contracts — How to Maximize Buyer Broker Agreements",
        "description": (
            "Improve your understanding of contracts, demonstrate your value to buyers and "
            "develop effective negotiation strategies."
        ),
    },
    {
        "id": "sheriff_sales",
        "tag": "CE: Sheriff Sales",
        "title": "Sheriff Sales — How to Track, Evaluate and Buy Properties",
        "description": (
            "Learn where to find upcoming sheriff sales, research properties, evaluate "
            "opportunities and understand potential risks."
        ),
    },
    {
        "id": "fair_housing",
        "tag": "CE: Fair Housing",
        "title": "Fair Housing — Real-World Applications",
        "description": (
            "Improve your understanding of Fair Housing requirements and avoid common "
            "professional mistakes."
        ),
    },
]


def _opts(*pairs: tuple[str, str]) -> list[dict]:
    return [{"id": oid, "label": label} for oid, label in pairs]


def _single(qid: str, prompt: str, *pairs: tuple[str, str]) -> dict:
    return {"id": qid, "prompt": prompt, "kind": "single", "options": _opts(*pairs)}


def _multi(qid: str, prompt: str, options: list[dict]) -> dict:
    return {"id": qid, "prompt": prompt, "kind": "multi", "options": options}


# Changing an option's id breaks the recommendation rules below; labels are safe to edit.
QUESTIONS: list[dict] = [
    _single(
        "licensed", "How long have you been a licensed real estate agent?",
        ("lt1", "Less than 1 year"), ("1-3", "1–3 years"), ("4-10", "4–10 years"),
        ("11-20", "11–20 years"), ("gt20", "More than 20 years"),
    ),
    _single(
        "closed_2026", "How many real estate transactions did you close in 2026?",
        ("0", "None"), ("1-5", "1–5"), ("6-10", "6–10"), ("11-20", "11–20"),
        ("21-30", "21–30"), ("gt30", "More than 30"),
    ),
    _single(
        "goal_2027", "How many transactions would you like to close in 2027?",
        ("1-5", "1–5"), ("6-10", "6–10"), ("11-20", "11–20"), ("21-30", "21–30"),
        ("gt30", "More than 30"),
    ),
    _multi(
        "improve", "What areas of your real estate business would you most like to improve?",
        _opts(
            ("listings", "Getting more listings"),
            ("buyers", "Finding qualified buyers"),
            ("converting", "Converting inquiries into customers"),
            ("negotiating", "Negotiating contracts"),
            ("leads", "Generating my own leads"),
            ("income", "Increasing my income"),
            ("liability", "Reducing my exposure to liability"),
            ("specialties", "Developing additional real estate specialties"),
            ("team", "Building a real estate team"),
        ),
    ),
    _single(
        "listing_ability", "How would you rate your ability to obtain new listings?",
        ("excellent", "Excellent — I consistently obtain listings."),
        ("good", "Good — but I would like to obtain more."),
        ("fair", "Fair — I occasionally obtain listings."),
        ("poor", "Poor — I primarily work with buyers."),
        ("help", "I need help developing a listing generation strategy."),
    ),
    _single(
        "buyer_agreements",
        "How comfortable are you explaining and obtaining signed Buyer Broker Agreements?",
        ("very", "Very comfortable"),
        ("somewhat", "Somewhat comfortable"),
        ("resistance", "I sometimes encounter resistance from buyers."),
        ("value", "I need help explaining my value and negotiating compensation."),
        ("training", "I would benefit from additional contract training."),
    ),
    _single(
        "sheriff_sales", "How familiar are you with purchasing real estate at sheriff sales?",
        ("purchased", "I have purchased properties at sheriff sales."),
        ("attended", "I have attended sheriff sales but never purchased a property."),
        ("basic", "I understand the basic process."),
        ("learn", "I would like to learn how to track, evaluate and purchase properties at sheriff sales."),
        ("no", "I am not interested in sheriff sales at this time."),
    ),
    _single(
        "fair_housing", "How confident are you in your knowledge of Fair Housing laws?",
        ("very", "Very confident"),
        ("somewhat", "Somewhat confident"),
        ("refresher", "I would benefit from a refresher course."),
        ("review", "I would like to review real-world situations and potential violations."),
    ),
    _multi(
        "classes",
        "Which of the following continuing education classes would you be interested in attending?",
        [{"id": c["id"], "label": c["title"], "description": c["description"]} for c in COURSES],
    ),
    _multi(
        "subjects", "What additional subjects would you like us to offer?",
        _opts(
            ("ai", "Artificial intelligence for real estate agents"),
            ("social", "Social media marketing and lead generation"),
            ("investing", "Real estate investing"),
            ("pricing", "Listing presentations and pricing strategies"),
            ("estate", "Estate and probate sales"),
            ("foreclosures", "Foreclosures and short sales"),
            ("negotiation", "Negotiation techniques"),
            ("bank_owned", "Working with bank-owned properties"),
            ("team", "Building and managing a real estate team"),
            ("broker", "Becoming a real estate broker"),
            (OTHER, "Other"),
        ),
    ),
    _single(
        "ce_progress",
        "How much continuing education have you completed for the current licensing cycle?",
        ("none", "None"), ("lt_half", "Less than half"), ("gt_half", "More than half"),
        ("almost", "Almost completed"), ("done", "All required hours completed"),
        ("unsure", "I am not sure"),
    ),
    _single(
        "format", "How would you prefer to attend continuing education classes?",
        ("zoom_am", "Live Zoom — weekday mornings"),
        ("zoom_pm", "Live Zoom — weekday afternoons"),
        ("zoom_eve", "Live Zoom — weekday evenings"),
        ("zoom_weekend", "Live Zoom — weekends"),
        ("online", "Asynchronous online — study at my own pace"),
        ("classroom", "In-person classroom"),
    ),
    _single(
        "timing", "When would you like to attend your next continuing education class?",
        ("asap", "As soon as possible"), ("30", "Within 30 days"), ("60", "Within 60 days"),
        ("90", "Within 90 days"), ("renewal", "Closer to my license renewal deadline"),
    ),
    _multi(
        "career",
        "Would you be interested in receiving information about additional career development "
        "opportunities?",
        [
            *_opts(
                ("broker", "Becoming a real estate broker"),
                ("team", "Building a real estate team"),
                ("production", "Increasing my annual production"),
                ("coaching", "Personal coaching and mentoring"),
                ("specialties", "Developing additional real estate specialties"),
            ),
            # Choosing this clears the others, and the other way round.
            {"id": "ce_only", "label": "Continuing education only", "exclusive": True},
        ],
    ),
    {
        "id": "new_skill",
        "prompt": (
            "If you could learn one new skill that would significantly improve your real estate "
            "business, what would it be?"
        ),
        "kind": "text",
        "options": [],
    },
]

# Answers that suggest a class the agent didn't pick themselves.
RECOMMEND_WHEN: dict[str, dict[str, set[str]]] = {
    "listings": {"improve": {"listings"}, "listing_ability": {"fair", "poor", "help"}},
    "contracts": {
        "improve": {"negotiating"},
        "buyer_agreements": {"resistance", "value", "training"},
    },
    "sheriff_sales": {"sheriff_sales": {"learn"}},
    "fair_housing": {"improve": {"liability"}, "fair_housing": {"refresher", "review"}},
}


def list_questions() -> list[dict]:
    return QUESTIONS


def _parse_answers(answers: list[dict]) -> tuple[dict[str, list[str]], dict[str, str]]:
    """Validated (option ids, written text) by question id. Skipped questions are left out."""
    by_id = {a.get("question_id"): a for a in answers}
    selected: dict[str, list[str]] = {}
    texts: dict[str, str] = {}
    for question in QUESTIONS:
        qid, prompt = question["id"], question["prompt"]
        answer = by_id.get(qid) or {}
        text = (answer.get("text") or "").strip()
        if question["kind"] == "text":
            if text:
                texts[qid] = text
            continue

        chosen = set(answer.get("option_ids") or [])
        options = {o["id"]: o for o in question["options"]}
        exclusive = any(options[c].get("exclusive") for c in chosen if c in options)
        if (
            not chosen <= options.keys()
            or (question["kind"] == "single" and len(chosen) > 1)
            or (exclusive and len(chosen) > 1)
        ):
            bad_request("INVALID_ANSWER", f"Invalid answer for: {prompt}", {"question_id": qid})
        if not chosen:
            if question["kind"] == "single":
                bad_request("INCOMPLETE_ANSWERS", f"Please answer: {prompt}", {"question_id": qid})
            continue
        selected[qid] = [oid for oid in options if oid in chosen]
        if OTHER in chosen and text:
            texts[qid] = text
    return selected, texts


def _breakdown(selected: dict[str, list[str]], texts: dict[str, str]) -> list[dict]:
    rows = []
    for question in QUESTIONS:
        qid = question["id"]
        if question["kind"] == "text":
            answer = texts.get(qid, SKIPPED)
        else:
            labels = []
            for option in question["options"]:
                if option["id"] not in selected.get(qid, []):
                    continue
                if option["id"] == OTHER and texts.get(qid):
                    labels.append(f"Other: {texts[qid]}")
                else:
                    labels.append(option["label"])
            answer = "; ".join(labels) or SKIPPED
        rows.append({"question_id": qid, "prompt": question["prompt"], "selected_label": answer})
    return rows


def _recommend(selected: dict[str, list[str]]) -> tuple[list[dict], str]:
    """Classes the agent picked first, then ones their answers point to. All four if neither."""

    def suggested(course_id: str) -> bool:
        return any(
            ids & set(selected.get(qid, [])) for qid, ids in RECOMMEND_WHEN[course_id].items()
        )

    picked_ids = selected.get("classes", [])
    picked = [c for c in COURSES if c["id"] in picked_ids]
    extra = [c for c in COURSES if c["id"] not in picked_ids and suggested(c["id"])]
    courses = [
        *({**c, "reason": "You selected this class"} for c in picked),
        *({**c, "reason": "Suggested by your answers"} for c in extra),
    ]
    if courses:
        return courses, "Based on your answers, these classes match your professional goals."
    return (
        [{**c, "reason": ""} for c in COURSES],
        "Your answers didn't point to one class in particular, so here are all four.",
    )


def _consent(email_consent: bool, sms_consent: bool, email_text: str | None, sms_text: str | None) -> dict:
    """Both boxes are optional and recorded separately, with the wording the agent agreed to."""
    agreed = [
        (text or "").strip()[:CONSENT_TEXT_MAX]
        for checked, text in ((email_consent, email_text), (sms_consent, sms_text))
        if checked
    ]
    fields: dict = {
        "email_consent": email_consent,
        "sms_consent": sms_consent,
        # Shared with the other quizzes' admin table and export: agreed to any marketing.
        "contact_consent": email_consent or sms_consent,
    }
    if agreed:
        fields["contact_consent_text"] = " | ".join(t for t in agreed if t) or None
        fields["contact_consent_at"] = datetime.now(timezone.utc).isoformat()
    return fields


def submit(
    first_name: str,
    last_name: str,
    email: str,
    answers: list[dict],
    *,
    phone: str | None = None,
    brokerage: str | None = None,
    attribution: dict | None = None,
    email_consent: bool = False,
    email_consent_text: str | None = None,
    sms_consent: bool = False,
    sms_consent_text: str | None = None,
) -> dict:
    first_name = (first_name or "").strip()
    last_name = (last_name or "").strip()
    email = (email or "").strip().lower()
    phone = (phone or "").strip() or None
    brokerage = (brokerage or "").strip() or None
    if not first_name or not last_name:
        bad_request("NAME_REQUIRED", "First and last name are required")
    if sms_consent and not phone:
        bad_request("PHONE_REQUIRED", "Enter a cell phone number to receive text messages")
    name = f"{first_name} {last_name}"

    selected, texts = _parse_answers(answers)
    breakdown = _breakdown(selected, texts)
    courses, summary = _recommend(selected)
    tags = [c["tag"] for c in COURSES if c["id"] in selected.get("classes", [])]
    consent = _consent(email_consent, sms_consent, email_consent_text, sms_consent_text)

    submission_id = str(uuid4())
    submission = {
        "id": submission_id,
        "quiz_type": QUIZ_TYPE,
        "name": name,
        "first_name": first_name,
        "last_name": last_name,
        "email": email,
        "phone": phone,
        "brokerage": brokerage,
        "answers": {**selected, **{f"{qid}_text": t for qid, t in texts.items()}},
        "tags": tags,
        "recommended_courses": [c["title"] for c in courses],
        "answer_summary": answer_summary(breakdown),
        **consent,
        "attribution": attribution or None,
        "lead_source": lead_source_label(attribution),
        "lead_channel": lead_channel(attribution),
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    saved = False
    if questionnaire_submissions_table is not None:
        try:
            questionnaire_submissions_table.put_item(Item=sanitize_item(submission))
            saved = True
        except ClientError as exc:
            logger.warning(
                "Could not save continuing education submission: %s",
                exc.response.get("Error", {}).get("Message", exc),
            )

    report = {
        "name": name,
        "first_name": first_name,
        "email": email,
        "phone": phone,
        "brokerage": brokerage,
        "tags": tags,
        "summary": summary,
        "courses": courses,
        "breakdown": breakdown,
        "answers": {b["question_id"]: b["selected_label"] for b in breakdown},
        "email_consent": email_consent,
        "sms_consent": sms_consent,
        "lead_channel": submission["lead_channel"],
        "lead_source": submission["lead_source"],
    }
    lead_notification_sent = send_continuing_education_lead_notification_email(report=report)
    if not saved and not lead_notification_sent:
        # Nobody on the team would ever see this lead, so let the agent retry.
        logger.error("Continuing education lead lost: not saved and not emailed, id=%s", submission_id)
        service_unavailable(
            "LEAD_NOT_RECORDED", "We couldn't send your answers. Please try again in a moment."
        )
    email_sent = False
    if QUESTIONNAIRE_SEND_USER_EMAIL:
        # The recommendations the agent asked for, so it doesn't depend on the marketing boxes.
        email_sent = send_continuing_education_results_email(report=report)

    logger.info(
        "Continuing education submit id=%s saved=%s channel=%s lead_email_sent=%s user_email_sent=%s",
        submission_id, saved, submission["lead_channel"], lead_notification_sent, email_sent,
    )
    return {
        "submission_id": submission_id,
        "first_name": first_name,
        "summary": summary,
        "courses": courses,
        "email_sent": email_sent,
        "lead_notification_sent": lead_notification_sent,
    }
