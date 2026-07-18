from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database.connection import get_db
from schemas.schemas import AnalysisRequest, ReportResponse
from models.models import Report, Resume, JobDescription
from agents.manager import WorkflowManager

router = APIRouter(prefix="/analysis", tags=["analysis"])

@router.post("/run", response_model=ReportResponse, status_code=status.HTTP_201_CREATED)
def run_analysis(
    payload: AnalysisRequest,
    db: Session = Depends(get_db)
):
    # Verify resume and job description exist
    resume = db.query(Resume).filter(Resume.id == payload.resume_id).first()
    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found"
        )
        
    job_desc = db.query(JobDescription).filter(JobDescription.id == payload.job_description_id).first()
    if not job_desc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job Description not found"
        )

    manager = WorkflowManager()
    workflow_state = manager.execute(
        resume_text=resume.parsed_content.get("raw_text", "") if isinstance(resume.parsed_content, dict) else "",
        job_description=job_desc.raw_text,
        parsed_resume=resume.parsed_content or {}
    )

    final_report = workflow_state["final_report"]

    report = Report(
        user_id="guest_usr",
        resume_id=resume.id,
        job_description_id=job_desc.id,
        ats_score=final_report["ats_score"],
        match_percentage=final_report["match_percentage"],
        missing_keywords=final_report["missing_keywords"],
        missing_skills=final_report["missing_skills"],
        improvement_suggestions=final_report["improvement_suggestions"],
        technical_questions=final_report["technical_questions"],
        hr_questions=final_report["hr_questions"],
        learning_roadmap=final_report["learning_roadmap"]
    )
    db.add(report)
    db.commit()
    db.refresh(report)

    return report
