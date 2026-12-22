from fastapi import APIRouter

from app.models import schemas
from app.services import continuing_education_service as service

router = APIRouter()


@router.get(
    "/continuing-education-questionnaire/questions",
    response_model=list[schemas.ContinuingEducationQuestionOut],
)
def get_continuing_education_questions():
    return service.list_questions()


@router.post(
    "/continuing-education-questionnaire/submit",
    response_model=schemas.ContinuingEducationSubmitOut,
)
def submit_continuing_education_questionnaire(body: schemas.ContinuingEducationSubmitIn):
    """Save and tag the agent lead, notify the team, and email the class recommendations."""
    return service.submit(
        body.first_name,
        body.last_name,
        str(body.email),
        [a.model_dump() for a in body.answers],
        phone=body.phone,
        brokerage=body.brokerage,
        email_consent=body.email_consent,
        email_consent_text=body.email_consent_text,
        sms_consent=body.sms_consent,
        sms_consent_text=body.sms_consent_text,
        attribution=body.attribution.model_dump(exclude_none=True) if body.attribution else None,
    )
