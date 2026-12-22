from pydantic import BaseModel, EmailStr, Field
from typing import Literal, Optional


class UserCreate(BaseModel):
    email: EmailStr
    full_name: str = Field(..., min_length=1, max_length=100)
    is_admin: bool = False


class UserOut(BaseModel):
    id: str
    email: EmailStr
    full_name: str
    is_admin: bool


class CourseCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    price_cents: int = Field(..., ge=0)
    owner_id: Optional[str] = Field(
        default=None,
        description="If omitted, the API sets owner to the authenticated admin's Cognito sub.",
    )
    is_published: bool = False


class CourseUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    price_cents: Optional[int] = Field(None, ge=0)
    is_published: Optional[bool] = None


class CourseOut(BaseModel):
    id: str
    title: str
    description: Optional[str] = None
    price_cents: int
    owner_id: str
    is_published: bool = False


class CourseAccessOut(BaseModel):
    has_access: bool
    course_id: str


class CheckoutConfirmRequest(BaseModel):
    session_id: str = Field(..., min_length=1)


class CheckoutConfirmOut(BaseModel):
    course_id: str
    has_access: bool
    already_recorded: bool = False


class PurchasedCourseOut(CourseOut):
    progress: int = 0
    completed_lessons: int = 0
    total_lessons: int = 0
    last_watched_lesson_id: Optional[str] = None


class LessonProgressUpdate(BaseModel):
    completed: Optional[bool] = None
    position_seconds: Optional[int] = Field(None, ge=0)


class LessonProgressOut(BaseModel):
    lesson_id: str
    completed: bool = False
    position_seconds: Optional[int] = None
    last_watched_at: Optional[str] = None


class CourseLessonProgressOut(BaseModel):
    lesson_id: str
    completed: bool = False
    position_seconds: Optional[int] = None
    last_watched_at: Optional[str] = None


class CourseProgressOut(BaseModel):
    course_id: str
    progress: int = 0
    completed_lessons: int = 0
    total_lessons: int = 0
    last_watched_lesson_id: Optional[str] = None
    lessons: list[CourseLessonProgressOut] = []


class LessonCreate(BaseModel):
    course_id: str = Field(..., min_length=1, max_length=100)
    title: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    order_index: int = Field(..., ge=0)
    video_s3_key: Optional[str] = Field(None, min_length=1, max_length=500)
    duration_seconds: Optional[int] = Field(None, ge=0)
    is_preview: bool = False
    is_published: bool = False


class LessonUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    order_index: Optional[int] = Field(None, ge=0)
    video_s3_key: Optional[str] = Field(None, min_length=1, max_length=500)
    duration_seconds: Optional[int] = Field(None, ge=0)
    is_preview: Optional[bool] = None
    is_published: Optional[bool] = None


class LessonOut(BaseModel):
    id: str
    course_id: str
    title: str
    description: Optional[str] = None
    order_index: int
    video_s3_key: Optional[str] = None
    duration_seconds: Optional[int] = None
    is_preview: bool = False
    is_published: bool = False


class VideoUploadRequest(BaseModel):
    course_id: str = Field(..., min_length=1, max_length=100)
    filename: str = Field(..., min_length=1, max_length=255)
    content_type: str = Field(default="video/mp4", pattern="^video/mp4$")


class LessonVideoUploadRequest(BaseModel):
    lesson_id: str = Field(..., min_length=1, max_length=100)
    filename: str = Field(..., min_length=1, max_length=255)
    content_type: str = Field(default="video/mp4", pattern="^video/mp4$")

class VideoUploadResponse(BaseModel):
    upload_url: str
    video_s3_key: str


class VideoUpdateRequest(BaseModel):
    video_s3_key: str = Field(..., min_length=1, max_length=500)
    duration_seconds: Optional[int] = Field(None, ge=0)


class QuestionnaireOptionIn(BaseModel):
    id: str = Field(..., min_length=1, max_length=50)
    label: str = Field(..., min_length=1, max_length=500)
    points: int = Field(..., ge=0, le=100)


class QuestionnaireOptionOut(BaseModel):
    id: str
    label: str


class QuestionnaireOptionAdminOut(QuestionnaireOptionOut):
    points: int


class QuestionnaireQuestionCreate(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=500)
    subtitle: Optional[str] = Field(None, max_length=500)
    order_index: int = Field(default=1, ge=0)
    is_active: bool = True
    allow_multiple: bool = False
    options: list[QuestionnaireOptionIn] = Field(..., min_length=2)


class QuestionnaireQuestionUpdate(BaseModel):
    prompt: Optional[str] = Field(None, min_length=1, max_length=500)
    subtitle: Optional[str] = Field(None, max_length=500)
    order_index: Optional[int] = Field(None, ge=0)
    is_active: Optional[bool] = None
    allow_multiple: Optional[bool] = None
    options: Optional[list[QuestionnaireOptionIn]] = Field(None, min_length=2)


class QuestionnaireQuestionPublicOut(BaseModel):
    id: str
    order_index: int
    prompt: str
    subtitle: str = ""
    allow_multiple: bool = False
    options: list[QuestionnaireOptionOut]


class QuestionnaireQuestionAdminOut(BaseModel):
    id: str
    order_index: int
    prompt: str
    is_active: bool = True
    options: list[QuestionnaireOptionAdminOut]


class QuestionnaireAnswerIn(BaseModel):
    question_id: str
    option_ids: list[str] = Field(..., min_length=1)


class LeadAttributionIn(BaseModel):
    """Where the lead came from (UTM tags / referrer), captured by the browser."""

    utm_source: str | None = Field(None, max_length=300)
    utm_medium: str | None = Field(None, max_length=300)
    utm_campaign: str | None = Field(None, max_length=300)
    utm_content: str | None = Field(None, max_length=300)
    utm_term: str | None = Field(None, max_length=300)
    referrer: str | None = Field(None, max_length=300)
    landing_page: str | None = Field(None, max_length=300)
    inferred_source: str | None = Field(None, max_length=300)


class QuestionnaireSubmitIn(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    phone: str | None = Field(None, max_length=30)
    answers: list[QuestionnaireAnswerIn] = Field(..., min_length=1)
    attribution: LeadAttributionIn | None = None
    # "You may contact me" checkbox. The quiz pages require it; None = an older page.
    contact_consent: bool | None = None
    # The exact checkbox wording the person agreed to, kept as a record.
    contact_consent_text: str | None = Field(None, max_length=600)


class HomeSaleSubmitIn(QuestionnaireSubmitIn):
    """Home Sale Readiness quiz submission (seller lead). Location is optional."""

    county: str = Field("", max_length=40)
    town: str = Field("", max_length=80)


class AgentCareerAnswerIn(BaseModel):
    """One answer: option text in `selected`, or `number`. Skipped questions are left out."""

    question_id: str = Field(..., max_length=50)
    selected: list[str] = Field(default_factory=list, max_length=20)
    number: int | None = None


class AgentCareerSubmitIn(BaseModel):
    """Career assessment for licensed agents (recruiting lead)."""

    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    phone: str | None = Field(None, max_length=30)
    answers: list[AgentCareerAnswerIn] = Field(default_factory=list, max_length=50)
    attribution: LeadAttributionIn | None = None
    contact_consent: bool
    contact_consent_text: str | None = Field(None, max_length=600)


class ContinuingEducationAnswerIn(BaseModel):
    """One answer: option ids, and/or written text (open question, or "Other")."""

    question_id: str = Field(..., max_length=50)
    option_ids: list[str] = Field(default_factory=list, max_length=20)
    text: str | None = Field(None, max_length=500)


class ContinuingEducationSubmitIn(BaseModel):
    """Continuing education questionnaire (licensed agent lead)."""

    first_name: str = Field(..., min_length=1, max_length=60)
    last_name: str = Field(..., min_length=1, max_length=60)
    email: EmailStr
    phone: str | None = Field(None, max_length=30)
    brokerage: str | None = Field(None, max_length=120)
    answers: list[ContinuingEducationAnswerIn] = Field(..., min_length=1, max_length=50)
    attribution: LeadAttributionIn | None = None
    # Two optional marketing boxes, with the exact wording shown next to each.
    email_consent: bool = False
    email_consent_text: str | None = Field(None, max_length=600)
    sms_consent: bool = False
    sms_consent_text: str | None = Field(None, max_length=600)


class ContactMessageIn(BaseModel):
    """Website contact form."""

    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    phone: str | None = Field(None, max_length=30)
    subject: str = Field("general", max_length=40)
    order_number: str | None = Field(None, max_length=100)
    message: str = Field(..., min_length=1, max_length=5000)
    # Hidden field real visitors never fill in; bots usually do.
    website: str | None = Field(None, max_length=300)
    attribution: LeadAttributionIn | None = None


class ContactMessageOut(BaseModel):
    sent: bool


class QuestionnairePreviewIn(BaseModel):
    answers: list[QuestionnaireAnswerIn] = Field(..., min_length=1)


class ResultLeanOut(BaseModel):
    """Two-sided result bar. position 0 = fully left, 100 = fully right."""

    left_label: str
    right_label: str
    position: int


class QuestionnairePreviewOut(BaseModel):
    """Result teaser shown before the contact form. Nothing is saved or emailed."""

    result: str
    result_title: str
    teaser: str
    lean: ResultLeanOut | None = None


class QuestionnaireSubmitOut(BaseModel):
    submission_id: str
    name: str
    readiness_label: str
    career_path: str
    career_path_title: str
    roadmap: str
    score: int
    max_score: int
    lean: ResultLeanOut | None = None
    email_sent: bool = False
    lead_notification_sent: bool = False


class LeadershipQuestionnaireSubmitOut(BaseModel):
    submission_id: str
    name: str
    outcome: str
    outcome_title: str
    outcome_summary: str
    roadmap: str
    lean: ResultLeanOut | None = None
    email_sent: bool = False
    lead_notification_sent: bool = False

class HomeSaleSubmitOut(BaseModel):
    submission_id: str
    name: str
    readiness_score: int
    readiness_label: str
    title: str
    summary: str
    roadmap: str
    priorities: list[str] = []
    negotiation_plan: list[str] = []
    listing_timing: str = ""
    lean: ResultLeanOut | None = None
    email_sent: bool = False
    lead_notification_sent: bool = False


class AgentCareerQuestionOut(BaseModel):
    id: str
    category: str
    prompt: str
    kind: Literal["single", "multi", "number"]
    options: list[str] = []
    min: int | None = None
    max: int | None = None
    placeholder: str | None = None


class AgentCareerMetricOut(BaseModel):
    label: str
    value: int | None = None


class AgentCareerAnswerOut(BaseModel):
    question: str
    answer: str


class AgentCareerSubmitOut(BaseModel):
    submission_id: str
    name: str
    headline: str
    metrics: list[AgentCareerMetricOut]
    insights: list[str]
    answers: list[AgentCareerAnswerOut]
    email_sent: bool = False
    lead_notification_sent: bool = False


class ContinuingEducationOptionOut(BaseModel):
    id: str
    label: str
    description: str = ""
    exclusive: bool = False


class ContinuingEducationQuestionOut(BaseModel):
    id: str
    prompt: str
    kind: Literal["single", "multi", "text"]
    options: list[ContinuingEducationOptionOut] = []


class ContinuingEducationCourseOut(BaseModel):
    id: str
    title: str
    description: str
    reason: str = ""


class ContinuingEducationSubmitOut(BaseModel):
    submission_id: str
    first_name: str
    summary: str
    courses: list[ContinuingEducationCourseOut]
    email_sent: bool = False
    lead_notification_sent: bool = False
