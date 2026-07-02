"""
CareerPilotState - the single shared state object LangGraph threads
through every agent node.

Each agent reads what it needs and writes only its own output keys.
This is what gives us real multi-agent *collaboration* rather than a
chain of isolated LLM calls: every downstream agent can see the full
trail of upstream reasoning (e.g. the Career Mentor Agent, as
orchestrator, reads the outputs of all 10 other agents to build the
final readiness score and recommendations).
"""
from typing import Any, Dict, List, Optional, TypedDict


class CareerPilotState(TypedDict, total=False):
    # --- identity / control ---
    user_id: int
    resume_id: Optional[int]
    job_id: Optional[int]

    # --- raw inputs ---
    resume_raw_text: str
    job_description: str
    github_username: Optional[str]

    # --- Agent 1: Resume Analysis ---
    candidate_profile: Dict[str, Any]  # structured skills/education/experience/projects
    ats_score: float

    # --- Agent 2: Skill Gap Analysis ---
    skill_gap: Dict[str, Any]  # missing_skills, strong_skills, match_percentage, roadmap

    # --- Agent 3: Job Matching ---
    job_matches: List[Dict[str, Any]]  # ranked list with scores/pros/cons

    # --- Agent 4: Resume Optimization ---
    optimized_resume: Dict[str, Any]

    # --- Agent 5: Cover Letter ---
    cover_letter: Dict[str, Any]

    # --- Agent 6: Interview Coach ---
    interview_questions: Dict[str, Any]
    interview_feedback: Dict[str, Any]

    # --- Agent 7: Learning Planner ---
    learning_plan: Dict[str, Any]

    # --- Agent 8: Portfolio Review ---
    portfolio_review: Dict[str, Any]

    # --- Agent 9: LinkedIn Optimization ---
    linkedin_content: Dict[str, Any]

    # --- Agent 10: Application Tracker ---
    application_status: Dict[str, Any]

    # --- Agent 11: Career Mentor (orchestrator's final synthesis) ---
    placement_readiness_score: float
    career_recommendations: Dict[str, Any]

    # --- workflow bookkeeping ---
    completed_agents: List[str]
    errors: List[str]
