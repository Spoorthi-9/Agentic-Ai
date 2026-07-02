"""Job description and application tracking models (feeds Agents 2, 3, 10)."""
import datetime as dt
import enum

from sqlalchemy import Column, DateTime, Enum, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import relationship

from app.db.session import Base


class ApplicationStatus(str, enum.Enum):
    SAVED = "saved"
    APPLIED = "applied"
    ONLINE_ASSESSMENT = "online_assessment"
    INTERVIEW = "interview"
    OFFER = "offer"
    REJECTED = "rejected"


class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    company = Column(String(255), nullable=False)
    role = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    required_skills = Column(JSON, nullable=True)  # extracted by Skill Gap Agent
    location = Column(String(255), nullable=True)
    source_url = Column(String(500), nullable=True)

    # Populated by Job Matching Agent
    match_score = Column(Integer, nullable=True)
    interview_difficulty = Column(String(30), nullable=True)  # easy | medium | hard

    created_at = Column(DateTime, default=dt.datetime.utcnow)

    applications = relationship("Application", back_populates="job", cascade="all, delete-orphan")


class Application(Base):
    __tablename__ = "applications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    job_id = Column(Integer, ForeignKey("jobs.id"), nullable=False)

    status = Column(Enum(ApplicationStatus), default=ApplicationStatus.SAVED, nullable=False)
    applied_date = Column(DateTime, nullable=True)
    deadline = Column(DateTime, nullable=True)
    notes = Column(Text, nullable=True)

    created_at = Column(DateTime, default=dt.datetime.utcnow)
    updated_at = Column(DateTime, default=dt.datetime.utcnow, onupdate=dt.datetime.utcnow)

    owner = relationship("User", back_populates="applications")
    job = relationship("Job", back_populates="applications")
