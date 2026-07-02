"""
Import every model here so Base.metadata is fully populated before
`Base.metadata.create_all()` runs in app startup / Alembic autogeneration.
"""
from app.models.user import User  # noqa: F401
from app.models.resume import Resume, Skill, Project  # noqa: F401
from app.models.job import Job, Application, ApplicationStatus  # noqa: F401
from app.models.agent_outputs import (  # noqa: F401
    LearningPlan,
    CoverLetter,
    InterviewSession,
    PortfolioSuggestion,
    LinkedInContent,
)
