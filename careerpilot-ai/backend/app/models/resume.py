"""Resume, extracted Skill, and Project models produced by Agent 1."""
import datetime as dt

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import relationship

from app.db.session import Base


class Resume(Base):
    __tablename__ = "resumes"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    original_filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    raw_text = Column(Text, nullable=True)

    # Structured output of the Resume Analysis Agent
    parsed_json = Column(JSON, nullable=True)
    ats_score = Column(Float, nullable=True)

    version = Column(Integer, default=1)  # supports "resume version history" bonus feature
    is_optimized = Column(Integer, default=0)  # 0 = original, 1 = agent-optimized variant

    created_at = Column(DateTime, default=dt.datetime.utcnow)

    owner = relationship("User", back_populates="resumes")
    skills = relationship("Skill", back_populates="resume", cascade="all, delete-orphan")
    projects = relationship("Project", back_populates="resume", cascade="all, delete-orphan")


class Skill(Base):
    __tablename__ = "skills"

    id = Column(Integer, primary_key=True, index=True)
    resume_id = Column(Integer, ForeignKey("resumes.id"), nullable=False)
    name = Column(String(120), nullable=False)
    category = Column(String(60), nullable=True)  # e.g. "language", "framework", "tool", "soft-skill"
    proficiency = Column(String(30), nullable=True)  # beginner | intermediate | advanced
    source = Column(String(30), default="resume")  # resume | github | manual

    resume = relationship("Resume", back_populates="skills")


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    resume_id = Column(Integer, ForeignKey("resumes.id"), nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    technologies = Column(JSON, nullable=True)  # list[str]
    github_url = Column(String(500), nullable=True)
    impact_statement = Column(Text, nullable=True)  # quantified achievement, if detected

    resume = relationship("Resume", back_populates="projects")
