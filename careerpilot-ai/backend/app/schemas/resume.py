"""Pydantic request/response schemas for the Resume Analysis endpoints."""
from typing import Any, Dict, List, Optional

from pydantic import BaseModel


class SkillOut(BaseModel):
    name: str
    category: Optional[str] = None
    proficiency: Optional[str] = None


class ProjectOut(BaseModel):
    title: str
    description: Optional[str] = None
    technologies: Optional[List[str]] = None
    github_url: Optional[str] = None
    impact_statement: Optional[str] = None


class ResumeAnalysisResponse(BaseModel):
    resume_id: int
    ats_score: float
    candidate_profile: Dict[str, Any]

    model_config = {"from_attributes": True}


class ResumeSummaryOut(BaseModel):
    id: int
    original_filename: str
    ats_score: Optional[float] = None
    version: int
    is_optimized: int

    model_config = {"from_attributes": True}
