from fastapi import APIRouter

from app.models import schemas
from app.services import agent_career_service as service

router = APIRouter()


@router.get(
    "/agent-career-assessment/questions",
    response_model=list[schemas.AgentCareerQuestionOut],
)
def get_agent_career_questions():
    return service.list_questions()


@router.post(
    "/agent-career-assessment/submit",
    response_model=schemas.AgentCareerSubmitOut,
)
def submit_agent_career_assessment(body: schemas.AgentCareerSubmitIn):
    """Save the agent lead, and email the review to the team and the agent."""
    return service.submit(
        body.name,
        str(body.email),
        [a.model_dump() for a in body.answers],
        phone=body.phone,
        contact_consent=body.contact_consent,
        consent_text=body.contact_consent_text,
        attribution=body.attribution.model_dump(exclude_none=True) if body.attribution else None,
    )
