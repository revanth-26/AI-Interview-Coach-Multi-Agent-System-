from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from database.connection import get_db
from schemas.schemas import ReportResponse
from models.models import Report

router = APIRouter(prefix="/report", tags=["report"])

@router.get("/user/reports", response_model=List[ReportResponse])
def get_user_reports(db: Session = Depends(get_db)):
    # Mock user ID for early testing / guest sessions
    user_id = "guest_usr"
    reports = db.query(Report).filter(Report.user_id == user_id).all()
    return reports

@router.get("/{report_id}", response_model=ReportResponse)
def get_report(report_id: int, db: Session = Depends(get_db)):
    report = db.query(Report).filter(Report.id == report_id).first()
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found"
        )
    return report
