import os
import time
import uuid
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from sqlalchemy.orm import Session
from database.connection import get_db
from schemas.schemas import ResumeResponse
from models.models import Resume
from middleware.auth_middleware import verify_firebase_token
from services.s3_service import S3Service
from agents.resume_agent import ResumeAgent

router = APIRouter(prefix="/resume", tags=["resume"])

MAX_FILE_SIZE_MB = 10
ALLOWED_EXTENSIONS = {".pdf", ".docx"}

@router.post("/upload", response_model=ResumeResponse, status_code=status.HTTP_201_CREATED)
async def upload_resume(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    token_data: dict = Depends(verify_firebase_token)
):
    user_id = token_data.get("uid")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User ID not found in authorization token."
        )

    # Validate file extension
    _, ext = os.path.splitext(file.filename.lower())
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file format. Supported extensions: {', '.join(ALLOWED_EXTENSIONS)}"
        )

    # Validate file size by reading content
    contents = await file.read()
    file_size_mb = len(contents) / (1024 * 1024)
    if file_size_mb > MAX_FILE_SIZE_MB:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds maximum allowed size of {MAX_FILE_SIZE_MB}MB."
        )
    
    # Reset read pointer for any downstream reads
    await file.seek(0)
    
    # Generate a unique path key for the S3 bucket to prevent collision
    # Format: user_id/timestamp_uuid_filename
    unique_suffix = uuid.uuid4().hex[:8]
    unique_filename = f"{user_id}/{int(time.time())}_{unique_suffix}_{file.filename}"
    
    # Upload to S3
    s3_service = S3Service()
    try:
        s3_url = s3_service.upload_file(contents, unique_filename, file.content_type)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to upload resume to storage: {str(e)}"
        )

    # Parse resume content with Phase 4 ResumeAgent
    resume_agent = ResumeAgent()
    file_type = "pdf" if ext == ".pdf" else "docx"
    parsed_content = resume_agent.parse(contents, file_type)
    
    # Save to db
    db_resume = Resume(
        user_id=user_id,
        filename=file.filename,
        s3_url=s3_url,
        parsed_content=parsed_content
    )
    db.add(db_resume)
    db.commit()
    db.refresh(db_resume)
    
    return db_resume

