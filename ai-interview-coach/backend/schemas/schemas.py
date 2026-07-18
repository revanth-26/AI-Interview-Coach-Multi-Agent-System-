from pydantic import BaseModel, EmailStr
from typing import List, Optional, Dict, Any
from datetime import datetime

# Common response models
class StatusResponse(BaseModel):
    status: str
    message: str

# User Schemas
class UserCreate(BaseModel):
    id: str  # Firebase UID
    email: EmailStr

class UserResponse(BaseModel):
    id: str
    email: EmailStr
    created_at: datetime

    class Config:
        from_attributes = True

# Resume Schemas
class ResumeResponse(BaseModel):
    id: int
    user_id: str
    filename: str
    s3_url: str
    parsed_content: Optional[Dict[str, Any]] = None
    created_at: datetime

    class Config:
        from_attributes = True

# Job Description Schemas
class JobDescriptionCreate(BaseModel):
    title: Optional[str] = None
    raw_text: str

class JobDescriptionResponse(BaseModel):
    id: int
    user_id: str
    title: Optional[str] = None
    raw_text: str
    created_at: datetime

    class Config:
        from_attributes = True

# Analysis Request / Trigger Schemas
class AnalysisRequest(BaseModel):
    resume_id: int
    job_description_id: int

# Report Response Schemas
class ReportResponse(BaseModel):
    id: int
    user_id: str
    resume_id: Optional[int]
    job_description_id: Optional[int]
    ats_score: int
    match_percentage: int
    missing_keywords: List[str]
    missing_skills: List[str]
    improvement_suggestions: List[str]
    technical_questions: List[Dict[str, Any]]
    hr_questions: List[Dict[str, Any]]
    learning_roadmap: Dict[str, Any]
    created_at: datetime

    class Config:
        from_attributes = True
