from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from database.connection import get_db
from schemas.schemas import JobDescriptionCreate, JobDescriptionResponse
from models.models import JobDescription

router = APIRouter(prefix="/job", tags=["job description"])

@router.post("/upload", response_model=JobDescriptionResponse, status_code=status.HTTP_201_CREATED)
def upload_job_description(
    payload: JobDescriptionCreate,
    db: Session = Depends(get_db)
):
    # Mock user ID for early testing / guest sessions
    user_id = "guest_usr"
    
    db_job_desc = JobDescription(
        user_id=user_id,
        title=payload.title or "Target Job Role",
        raw_text=payload.raw_text
    )
    db.add(db_job_desc)
    db.commit()
    db.refresh(db_job_desc)
    
    return db_job_desc
