from datetime import datetime
from pydantic import BaseModel


class ResumeResponse(BaseModel):
    id: int
    filename: str
    skills: list[str]
    uploaded_at: datetime


class MatchResponse(BaseModel):
    job_id: int
    match_score: int
    matched_skills: list[str]
    missing_skills: list[str]