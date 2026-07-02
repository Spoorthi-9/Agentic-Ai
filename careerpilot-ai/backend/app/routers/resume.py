"""
Resume endpoints - upload a PDF resume and run it through
Agent 1 (Resume Analysis Agent).

This is the entry point of the whole CareerPilot workflow: everything
downstream (Skill Gap, Job Matching, Optimization, Cover Letter,
Interview Coach, Learning Planner, Career Mentor) consumes the
candidate_profile produced here.
"""
from typing import List

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session

from app.agents.resume_analysis_agent import ResumeAnalysisAgent
from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.resume import Resume, Skill, Project
from app.models.user import User
from app.schemas.resume import ResumeAnalysisResponse, ResumeSummaryOut
from app.utils.file_storage import save_upload
from app.utils.pdf_parser import extract_text_from_pdf

router = APIRouter(prefix="/resumes", tags=["Resume Analysis Agent"])


@router.post("/upload", response_model=ResumeAnalysisResponse, status_code=201)
def upload_resume(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Upload a PDF resume. Runs it through Agent 1 synchronously and
    persists both the raw structured profile and normalized Skill /
    Project rows so other agents and the dashboard can query them
    relationally (e.g. skill radar chart, project cards).
    """
    try:
        file_path = save_upload(file, current_user.id)
        raw_text = extract_text_from_pdf(file_path)
    except (ValueError, FileNotFoundError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    agent = ResumeAnalysisAgent()
    try:
        result = agent.run({"resume_raw_text": raw_text})
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=502, detail=f"Resume analysis failed: {exc}") from exc

    profile = result["candidate_profile"]
    ats_score = result["ats_score"]

    # Determine version number for resume history (bonus feature)
    existing_count = db.query(Resume).filter(Resume.user_id == current_user.id).count()

    resume = Resume(
        user_id=current_user.id,
        original_filename=file.filename or "resume.pdf",
        file_path=file_path,
        raw_text=raw_text,
        parsed_json=profile,
        ats_score=ats_score,
        version=existing_count + 1,
    )
    db.add(resume)
    db.commit()
    db.refresh(resume)

    _persist_skills_and_projects(db, resume.id, profile)

    return ResumeAnalysisResponse(
        resume_id=resume.id, ats_score=ats_score, candidate_profile=profile
    )


@router.get("", response_model=List[ResumeSummaryOut])
def list_resumes(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    """List all resume versions for the current user (resume version history)."""
    return (
        db.query(Resume)
        .filter(Resume.user_id == current_user.id)
        .order_by(Resume.created_at.desc())
        .all()
    )


@router.get("/{resume_id}", response_model=ResumeAnalysisResponse)
def get_resume(
    resume_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    resume = (
        db.query(Resume)
        .filter(Resume.id == resume_id, Resume.user_id == current_user.id)
        .first()
    )
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    return ResumeAnalysisResponse(
        resume_id=resume.id,
        ats_score=resume.ats_score or 0.0,
        candidate_profile=resume.parsed_json or {},
    )


def _persist_skills_and_projects(db: Session, resume_id: int, profile: dict) -> None:
    for skill in profile.get("skills", []):
        db.add(
            Skill(
                resume_id=resume_id,
                name=skill.get("name", "")[:120],
                category=skill.get("category"),
                proficiency=skill.get("proficiency"),
            )
        )
    for project in profile.get("projects", []):
        db.add(
            Project(
                resume_id=resume_id,
                title=project.get("title", "Untitled Project")[:255],
                description=project.get("description"),
                technologies=project.get("technologies"),
                github_url=project.get("github_url"),
                impact_statement=project.get("impact_statement"),
            )
        )
    db.commit()
