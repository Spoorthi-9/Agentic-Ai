"""
Persisted outputs of the remaining agents (7, 5, 6, 8, 9).

Kept in one module because each is a fairly small artifact table -
splitting further would add navigation overhead without benefit.
"""
import datetime as dt

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import relationship

from app.db.session import Base


class LearningPlan(Base):
    """Output of Agent 7 - Learning Planner Agent."""
    __tablename__ = "learning_plans"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    job_id = Column(Integer, ForeignKey("jobs.id"), nullable=True)

    missing_skills = Column(JSON, nullable=True)  # list[str]
    weekly_roadmap = Column(JSON, nullable=True)  # list[{week, focus, tasks, hours}]
    recommended_courses = Column(JSON, nullable=True)
    mini_projects = Column(JSON, nullable=True)
    progress_percent = Column(Float, default=0.0)

    created_at = Column(DateTime, default=dt.datetime.utcnow)

    owner = relationship("User", back_populates="learning_plans")


class CoverLetter(Base):
    """Output of Agent 5 - Cover Letter Agent."""
    __tablename__ = "cover_letters"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    job_id = Column(Integer, ForeignKey("jobs.id"), nullable=True)

    tone = Column(String(30), default="professional")  # formal | professional | friendly
    content = Column(Text, nullable=False)
    pdf_path = Column(String(500), nullable=True)

    created_at = Column(DateTime, default=dt.datetime.utcnow)

    owner = relationship("User", back_populates="cover_letters")


class InterviewSession(Base):
    """Output of Agent 6 - Interview Coach Agent."""
    __tablename__ = "interview_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    job_id = Column(Integer, ForeignKey("jobs.id"), nullable=True)

    mode = Column(String(30), default="mock")  # hr | technical | coding | system_design | behavioral | mock
    questions = Column(JSON, nullable=True)  # list[{question, ideal_answer, hint, difficulty}]
    responses = Column(JSON, nullable=True)  # user's answers, for mock mode
    feedback = Column(JSON, nullable=True)
    readiness_score = Column(Float, nullable=True)

    created_at = Column(DateTime, default=dt.datetime.utcnow)

    owner = relationship("User", back_populates="interview_sessions")


class PortfolioSuggestion(Base):
    """Output of Agent 8 - Portfolio Review Agent."""
    __tablename__ = "portfolio_suggestions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    resume_id = Column(Integer, ForeignKey("resumes.id"), nullable=True)

    github_username = Column(String(120), nullable=True)
    suggestions = Column(JSON, nullable=True)  # list[{project, issue, suggestion}]
    readme_improvements = Column(JSON, nullable=True)
    missing_technologies = Column(JSON, nullable=True)

    created_at = Column(DateTime, default=dt.datetime.utcnow)


class LinkedInContent(Base):
    """Output of Agent 9 - LinkedIn Optimization Agent."""
    __tablename__ = "linkedin_content"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    resume_id = Column(Integer, ForeignKey("resumes.id"), nullable=True)

    headline = Column(String(255), nullable=True)
    about_section = Column(Text, nullable=True)
    featured_skills = Column(JSON, nullable=True)
    experience_descriptions = Column(JSON, nullable=True)
    networking_templates = Column(JSON, nullable=True)

    created_at = Column(DateTime, default=dt.datetime.utcnow)
